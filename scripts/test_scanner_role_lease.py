import copy
import unittest
from investigator.adapters.scanner_role_lease import contributor


class LeaseTests(unittest.TestCase):
    def lease(self,rows,records,**extra):
        def create(principal,role):rows.append({'id':'temporary','principal':{'id':principal,'type':'ServicePrincipal'},'role':role})
        def update(identity,role):next(a for a in rows if a['id']==identity)['role']=role
        def delete(identity):rows[:]=[a for a in rows if a['id']!=identity]
        return contributor(workspace='workspace',principal='scanner',approved_workspaces={'workspace'},
                           list_roles=lambda:copy.deepcopy(rows),create=create,update=update,delete=delete,record=records.append,**extra)

    def test_scan_failure_removes_new_grant_without_touching_shared_assignment(self):
        shared={'id':'shared','principal':{'id':'other-group','type':'Group'},'role':'Member'}
        rows=[copy.deepcopy(shared)];records=[]
        with self.assertRaisesRegex(RuntimeError,'scan failed'):
            with self.lease(rows,records):raise RuntimeError('scan failed')
        self.assertEqual(rows,[shared])
        self.assertEqual(records[-1]['status'],'TEMPORARY_WRITE_REMOVED_AND_VERIFIED')

    def test_existing_viewer_is_preserved_on_success(self):
        rows=[{'id':'existing','principal':{'id':'scanner','type':'ServicePrincipal'},'role':'Viewer'}];before=copy.deepcopy(rows);records=[]
        with self.lease(rows,records):self.assertEqual(rows[0]['role'],'Contributor')
        self.assertEqual(rows,before)

    def test_standing_write_is_not_silently_restored_or_changed(self):
        rows=[{'id':'existing','principal':{'id':'scanner','type':'ServicePrincipal'},'role':'Contributor'}];before=copy.deepcopy(rows)
        with self.assertRaisesRegex(ValueError,'REQUIRES_AUDIT'):
            with self.lease(rows,[]):self.fail('scan must not start')
        self.assertEqual(rows,before)


if __name__=='__main__':unittest.main()
