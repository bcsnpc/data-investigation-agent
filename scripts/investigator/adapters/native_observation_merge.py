"""Retain explicit native API observations omitted by a basic item scan.

Identity or endpoint conflicts fail closed. No display-name search, credential
collection, query, permission grant or data operation is performed here.
"""
from copy import deepcopy
from uuid import UUID
import re
from ..estate_graph_contract import digest


def merge(scanned,installed):
    result=deepcopy(scanned);by={a['id']:a for a in result}
    for observation in installed:
        kind=observation.get('kind')
        if kind=='NativeItemRelationMetadata':
            if observation['id'] not in by:
                result.append(deepcopy(observation));by[observation['id']]=result[-1]
            continue
        provenance=observation.get('provenance',{})
        if not isinstance(provenance,dict) or provenance.get('source')!='NATIVE_API_READ':continue
        meta=observation.get('metadata',{})
        if kind=='SourceConnection':
            identity=meta.get('id');UUID(identity)
            details=meta.get('connectionDetails',{})
            if (set(meta)!={'id','connectionDetails'} or set(details)!={'type','path'} or
                    observation['id']!='fabric-connection://'+identity or details.get('type')!='SQL' or
                    not isinstance(details.get('path'),str) or details['path'].count(';')!=1 or
                    any(c in details['path'] for c in '=\r\n')):
                raise ValueError('NATIVE_CONNECTION_OBSERVATION_INVALID')
            if observation['id'] not in by:
                result.append(deepcopy(observation));by[observation['id']]=result[-1]
            else:
                target=by[observation['id']]['metadata']
                if target.get('id',identity)!=identity:raise ValueError('NATIVE_METADATA_OBSERVATION_CONFLICT')
                current_details=target.setdefault('connectionDetails',{})
                if any(k in current_details and current_details[k]!=v for k,v in details.items()):
                    raise ValueError('NATIVE_METADATA_OBSERVATION_CONFLICT')
                target['id']=identity;current_details.update(details)
                by[observation['id']]['content_hash']=digest(target)
            continue
        if kind not in ('Lakehouse','Warehouse'):continue
        current=by.get(observation['id'])
        if not current:raise ValueError('NATIVE_METADATA_OBSERVATION_TARGET_ABSENT')
        workspace,item=observation['id'].removeprefix('fabric://').split('/')
        expected={'id':item,'workspaceId':workspace,'type':kind,'displayName':observation['name']}
        if current['kind']!=kind or current['name']!=observation['name'] or any(meta.get(k)!=v for k,v in expected.items()):
            raise ValueError('NATIVE_METADATA_OBSERVATION_IDENTITY_CONFLICT')
        if any(k in current['metadata'] and current['metadata'][k]!=v for k,v in expected.items()):
            raise ValueError('NATIVE_METADATA_OBSERVATION_IDENTITY_CONFLICT')
        source=meta.get('properties',{})
        key='connectionString' if kind=='Warehouse' else 'sqlEndpointProperties'
        if key not in source:continue
        binding=source[key]
        if kind=='Lakehouse':
            if not isinstance(binding,dict):raise ValueError('NATIVE_ENDPOINT_OBSERVATION_INVALID')
            UUID(binding['id']);binding={k:binding[k] for k in ('id','connectionString')}
        server=binding if kind=='Warehouse' else binding['connectionString']
        if not isinstance(server,str) or not re.fullmatch(r'[A-Za-z0-9.-]+',server):
            raise ValueError('NATIVE_ENDPOINT_OBSERVATION_INVALID')
        properties=current['metadata'].setdefault('properties',{})
        if kind=='Warehouse':
            if properties.get(key) not in (None,'',binding):raise ValueError('NATIVE_METADATA_OBSERVATION_CONFLICT')
            properties[key]=binding
        else:
            target=properties.setdefault(key,{})
            if any(target.get(k) not in (None,'',v) for k,v in binding.items()):
                raise ValueError('NATIVE_METADATA_OBSERVATION_CONFLICT')
            target.update(binding)
        current['metadata'].update(expected)
        current['content_hash']=digest(current['metadata'])
        current['provenance']={'source':'NATIVE_API_READ','retained_observation_hash':digest(observation)}
    return result
