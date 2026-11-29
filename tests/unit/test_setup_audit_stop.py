"""A stopped unit is not proof of owned Audit interval revocation."""
import unittest
from unittest.mock import patch
from api.setup_manager import AuditAdapter
from api.pilot_sessions import Denied

class AuditStopTests(unittest.TestCase):
 def setUp(self):self.adapter=AuditAdapter();self.entry=dict(source='source',activation='activation',generation='generation')
 def status(self,**changes):
  value=dict(result='status',source='source',reader_connected=False,interval=dict(activation='activation',generation='generation',state='active'));value.update(changes);return value
 def test_inactive_backend_never_reports_verified_stop_or_starts_anything(self):
  with patch.object(self.adapter,'active',return_value=False),patch('engine.ingestion.m3_control.request') as request,patch.object(self.adapter,'command') as command:
   self.assertIs(self.adapter.stop(self.entry),False);request.assert_not_called();command.assert_not_called()
 def test_matched_revoked_interval_then_scoped_unit_stop(self):
  revoked=self.status(interval=dict(activation='activation',generation='generation',state='revoked'))
  with patch.object(self.adapter,'active',side_effect=[True,False,False,False,False]),patch.object(self.adapter,'owned_readers_absent',return_value=True),patch('engine.ingestion.m3_control.request',side_effect=[self.status(),dict(version=3,result='deactivated',activation='activation'),revoked]),patch.object(self.adapter,'command') as command:
   self.assertTrue(self.adapter.stop(self.entry));command.assert_called_once()
 def test_foreign_or_wrong_generation_revocation_never_stops_units(self):
  for change in ('source','generation'):
   revoked=self.status(interval=dict(activation='activation',generation='generation',state='revoked'))
   if change=='source':revoked['source']='other'
   else:revoked['interval']['generation']='other'
   with patch.object(self.adapter,'active',return_value=True),patch('engine.ingestion.m3_control.request',side_effect=[self.status(),dict(version=3,result='deactivated',activation='activation'),revoked]),patch.object(self.adapter,'command') as command:
    with self.assertRaises(Denied):self.adapter.stop(self.entry)
    command.assert_not_called()

if __name__=='__main__':unittest.main()
