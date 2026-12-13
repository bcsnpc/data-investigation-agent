import unittest
from investigator.adapters.sql_permissions_audit import explain
from investigator.adapters.sql_permission_sources import COLUMNS


def record(**values):
    return {**dict.fromkeys(COLUMNS),**values}


class AuditTests(unittest.TestCase):
    def test_schema_owned_by_a_read_role_is_flagged_without_dia_membership(self):
        owner=record(record_kind='ROLE_SCHEMA_OWNER',principal_id=8,principal_name='analytics',principal_type='DATABASE_ROLE',
                     permission_name='CONTROL',permission_state='IMPLICIT_OWNERSHIP',scope_class='SCHEMA',scope_name='reporting')
        capability=record(record_kind='ROLE_READ_CAPABILITY',principal_id=8,principal_name='analytics',principal_type='DATABASE_ROLE',
                          permission_name='SELECT',permission_state='GRANT')
        effective={'status':'AVAILABLE','rights':[]}
        result=explain(effective,{'status':'AVAILABLE','records':[owner,capability]})
        self.assertEqual(result['status'],'NO_WRITE_RIGHTS_FOUND')
        self.assertEqual(result['exceptions'][0]['reason'],'READ_ROLE_OWNS_SCHEMA')
        self.assertEqual(result['exceptions'][0]['sources'][0]['principal_name'],'analytics')
        # Removing ownership, rather than changing role membership, clears it.
        self.assertEqual(explain(effective,{'status':'AVAILABLE','records':[capability]})['status'],'NO_WRITE_RIGHTS_FOUND')

    def test_builtin_and_inherited_read_roles_are_detected_without_role_name_matching(self):
        owner=record(record_kind='ROLE_SCHEMA_OWNER',principal_id=8,principal_name='report_consumers',principal_type='DATABASE_ROLE',
                     permission_name='CONTROL',permission_state='IMPLICIT_OWNERSHIP',scope_class='SCHEMA',scope_name='empty_area')
        parent=record(record_kind='ROLE_PARENT',principal_id=8,principal_name='report_consumers',principal_type='DATABASE_ROLE',
                      via_id=9,via_name='db_datareader')
        built_in=record(record_kind='ROLE_SCHEMA_OWNER',principal_id=9,principal_name='db_datareader',principal_type='DATABASE_ROLE',
                        permission_name='CONTROL',permission_state='IMPLICIT_OWNERSHIP',scope_class='SCHEMA',scope_name='db_datareader')
        result=explain({'status':'AVAILABLE','rights':[]},{'status':'AVAILABLE','records':[owner,parent,built_in]})
        self.assertEqual({f['scope_name'] for f in result['exceptions']},{'[empty_area]','[db_datareader]'})
        inherited=explain({'status':'AVAILABLE','rights':[]},{'status':'AVAILABLE','records':[owner,parent]})
        self.assertEqual([f['scope_name'] for f in inherited['exceptions']],['[empty_area]'])
        # A suggestive name alone is not permission evidence.
        self.assertEqual(explain({'status':'AVAILABLE','rights':[]},{'status':'AVAILABLE','records':[owner]})['status'],'NO_WRITE_RIGHTS_FOUND')

    def test_schema_control_and_group_grant_option_preserve_native_source(self):
        effective={'status':'AVAILABLE','rights':[{'scope_class':'SCHEMA','scope_name':'[a]]b]','permission_name':'ALTER'}]}
        owner=record(record_kind='SCHEMA_OWNER',principal_name='owner-role',principal_type='DATABASE_ROLE',
                     permission_name='CONTROL',permission_state='IMPLICIT_OWNERSHIP',scope_class='SCHEMA',scope_name='a]b')
        result=explain(effective,{'status':'AVAILABLE','records':[owner]})
        self.assertEqual(result['findings'][0]['sources'][0]['principal_name'],'owner-role')
        grant=record(record_kind='GRANT',principal_name='shared',principal_type='EXTERNAL_GROUP',
                     permission_name='SELECT',permission_state='GRANT_WITH_GRANT_OPTION',scope_class='SCHEMA',scope_name='dbo')
        result=explain({'status':'AVAILABLE','rights':[]},{'status':'AVAILABLE','records':[grant]})
        self.assertEqual(result['findings'][0]['sources'][0]['kind'],'group')

    def test_direct_group_role_and_public_sources_are_not_confused(self):
        effective={'status':'AVAILABLE','rights':[{'scope_class':'OBJECT','scope_name':'[dbo].[Entries]','permission_name':'INSERT'}]}
        for principal_type,name,kind in [('EXTERNAL_USER','application','direct'),('EXTERNAL_GROUP','shared-readers','group'),('DATABASE_ROLE','writer-role','role'),('DATABASE_ROLE','public','public')]:
            sources={'status':'AVAILABLE','records':[record(record_kind='GRANT',principal_id=7,principal_name=name,principal_type=principal_type,permission_name='INSERT',permission_state='GRANT',scope_class='OBJECT_OR_COLUMN',scope_name='[dbo].[Entries]')]}
            result=explain(effective,sources)
            self.assertEqual(result['status'],'WRITE_RIGHTS_FOUND')
            self.assertEqual(result['findings'][0]['sources'][0]['kind'],kind)
        result=explain(effective,{'status':'AVAILABLE','records':[]})
        self.assertEqual(result['findings'][0]['source_status'],'UNVERIFIED')

    def test_fixed_role_and_ownership_sources(self):
        effective={'status':'AVAILABLE','rights':[{'scope_class':'OBJECT','scope_name':'[dbo].[Entries]','permission_name':'UPDATE'}]}
        role=record(record_kind='TOKEN',principal_name='db_datawriter',principal_type='DATABASE_ROLE')
        result=explain(effective,{'status':'AVAILABLE','records':[role]})
        self.assertEqual(result['findings'][0]['sources'][0]['kind'],'role')
        owner=record(record_kind='SCHEMA_OWNER',principal_name='application',principal_type='EXTERNAL_USER',permission_name='CONTROL',permission_state='IMPLICIT_OWNERSHIP',scope_class='SCHEMA',scope_name='dbo')
        result=explain(effective,{'status':'AVAILABLE','records':[owner]})
        self.assertEqual(result['findings'][0]['sources'][0]['kind'],'ownership')

    def test_only_verified_active_history_insert_is_an_exception(self):
        right={'scope_class':'OBJECT','scope_name':'[audit].[prior]','permission_name':'INSERT'}
        temporal=record(record_kind='TEMPORAL_HISTORY',scope_name=right['scope_name'],permission_state='SYSTEM_VERSIONING_ON',via_id=42,via_name='[app].[current]')
        effective={'status':'AVAILABLE','rights':[right]}
        for rows in ([],[{**temporal,'permission_state':'OFF'}],[{**temporal,'via_id':None}]):
            self.assertEqual(explain(effective,{'status':'AVAILABLE','records':rows})['status'],'WRITE_RIGHTS_FOUND')
        result=explain(effective,{'status':'AVAILABLE','records':[temporal]})
        self.assertEqual(result['status'],'NO_WRITE_RIGHTS_FOUND');self.assertEqual(result['exceptions'][0]['sources'][0]['via_id'],42)
        effective['rights'].append({**right,'permission_name':'CONTROL'})
        self.assertEqual(explain(effective,{'status':'AVAILABLE','records':[temporal]})['status'],'WRITE_RIGHTS_FOUND')

    def test_missing_or_truncated_metadata_never_means_read_only(self):
        for status in ('TRUNCATED','UNAVAILABLE'):
            result=explain({'status':status,'rights':[]},{'status':'AVAILABLE','records':[]})
            self.assertEqual(result['status'],'UNVERIFIED')

    def test_select_grant_option_is_reported_without_calling_select_a_data_write(self):
        grant=record(record_kind='GRANT',principal_name='application',principal_type='EXTERNAL_USER',permission_name='SELECT',permission_state='GRANT_WITH_GRANT_OPTION',scope_class='SCHEMA',scope_name='dbo')
        result=explain({'status':'AVAILABLE','rights':[]},{'status':'AVAILABLE','records':[grant]})
        self.assertEqual(result['findings'][0]['permission_name'],'GRANT OPTION SELECT')


if __name__=='__main__':unittest.main()
