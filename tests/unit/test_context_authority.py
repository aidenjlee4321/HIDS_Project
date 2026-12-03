import copy
import os
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from engine.ingestion.context_authority import Authority,trusted
from engine.ingestion import context_contract as c
from tests.unit.test_context_contract import source


class ContextAuthority(unittest.TestCase):
    def test_trusted_metadata_rejects_noncanonical_and_unsafe_ancestors_before_open(self):
        for path in ('relative.json','//run/hids/context/file.json','/run/hids/context/../file.json'):
            with patch('engine.ingestion.context_authority.os.open') as opened:
                with self.assertRaises(c.c.Invalid):trusted(path)
                opened.assert_not_called()
        for owner,mode in ((0,stat.S_IFLNK|0o755),(0,stat.S_IFDIR|0o777),(1001,stat.S_IFDIR|0o755)):
            def info(path):
                return SimpleNamespace(st_uid=owner if path==Path('/run/hids') else 0,
                                       st_mode=mode if path==Path('/run/hids') else stat.S_IFDIR|0o755)
            with patch.object(Path,'lstat',info),patch('engine.ingestion.context_authority.os.open') as opened:
                with self.assertRaises(c.c.Invalid):trusted('/run/hids/context/file.json')
                opened.assert_not_called()

    def test_trusted_metadata_rechecks_chain_and_opens_leaf_without_following_or_blocking(self):
        raw=b'{"safe":true}';parents=[]
        def info(path):parents.append(path);return SimpleNamespace(st_uid=0,st_mode=stat.S_IFDIR|0o755)
        leaf=SimpleNamespace(st_uid=0,st_nlink=1,st_mode=stat.S_IFREG|0o444,st_size=len(raw))
        path=Path('/run/hids/context/file.json')
        with patch.object(Path,'lstat',info),patch('engine.ingestion.context_authority.os.open',return_value=77) as opened,patch('engine.ingestion.context_authority.os.fstat',return_value=leaf),patch('engine.ingestion.context_authority.os.read',side_effect=[raw,b'',raw,b'']),patch('engine.ingestion.context_authority.os.close') as closed:
            self.assertEqual(trusted(path,4096,mode=0o444),{'safe':True})
            self.assertEqual(trusted(path,4096,mode=0o444),{'safe':True})
        self.assertEqual(parents,list(path.parents)*2);self.assertEqual(opened.call_count,2)
        self.assertTrue(all(call.args[1]&(os.O_NOFOLLOW|os.O_NONBLOCK)==os.O_NOFOLLOW|os.O_NONBLOCK for call in opened.call_args_list))
        self.assertEqual(closed.call_count,2)
    def setUp(self):
        self.source=source();self.source['mode']='live'
        self.grants=[dict(version=1,source=self.source,authorized_uid=uid,expires_ns='2000') for uid in (1001,1002)]
        self.authority=Authority(self.source,1001,1002,now=lambda:1000)

    def run_grants(self,grants):
        with patch('engine.ingestion.context_authority.trusted',side_effect=grants) as read,patch('pathlib.Path.read_text',return_value=self.source['boot_id']+'\n'):
            self.authority();return read

    def test_reopens_both_current_paths_each_time(self):
        read=self.run_grants(self.grants);self.assertEqual(read.call_count,2)
        self.assertEqual([x.args[0].name for x in read.call_args_list],['reader.authority.json','backend.authority.json'])
        with self.assertRaises(FileNotFoundError):self.run_grants([copy.deepcopy(self.grants[0]),FileNotFoundError()])

    def test_missing_replaced_expired_wrong_uid_boot_and_generation_reject(self):
        for key,replacement in [('authorized_uid',1003),('expires_ns','1000'),('version',True)]:
            grants=copy.deepcopy(self.grants);grants[1][key]=replacement
            with self.assertRaises(c.c.Invalid):self.run_grants(grants)
        grants=copy.deepcopy(self.grants);grants[1]['source']['generation']='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
        with self.assertRaises(c.c.Invalid):self.run_grants(grants)
        with patch('engine.ingestion.context_authority.trusted',side_effect=self.grants),patch('pathlib.Path.read_text',return_value='wrong boot'):
            with self.assertRaises(c.c.Invalid):self.authority()

if __name__=='__main__':unittest.main()
