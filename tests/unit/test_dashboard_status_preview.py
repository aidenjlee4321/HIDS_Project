"""R-01 synthetic-only evidence states. No OS status reader or authorization added."""
import copy
import unittest
from api.status_preview import build_preview,project_source,presentation,InvalidStatus

STAMP='2026-11-14T12:00:00.000000Z'
def source(name='proc_lifecycle',**changes):
 value=dict(id=name,selected=False,supported=True,preflight='eligible',units=dict(runtime='inactive',collector='inactive',backend='inactive',socket='inactive'),ownership='unconfirmed',delivery='unconfirmed',gap=None,capacity=None);value.update(changes);return value
def sample(process=None):return build_preview([source('audit_exec'),source('journal_auth',supported=False,preflight='unsupported'),process or source()],STAMP)
def active(**changes):return source(selected=True,units=dict.fromkeys(('runtime','collector','backend','socket'),'active'),ownership='matched',**changes)

class StatusPreviewTests(unittest.TestCase):
 def test_inactive_is_stopped_not_healthy(self):
  self.assertEqual(project_source(source())['state'],'stopped');self.assertEqual(presentation(sample(),0),'stopped')
 def test_saved_selection_does_not_authorize_restart(self):self.assertEqual(project_source(source(selected=True))['state'],'activation_required')
 def test_active_components_do_not_prove_delivery(self):self.assertEqual(project_source(active())['state'],'delivery_unconfirmed')
 def test_observed_delivery_requires_selection_and_matched_active_interval(self):
  self.assertEqual(project_source(active(delivery='observed'))['state'],'receiving')
  for field,value in [('selected',False),('ownership','unconfirmed')]:
   row=active(delivery='observed');row[field]=value;projected=project_source(row)
   self.assertEqual(projected['state'],'unknown');self.assertEqual(projected['delivery'],'unconfirmed')
 def test_failed_unknown_and_inconsistent_parts_never_receiving(self):
  for state in ('failed','unknown','inactive'):
   row=active(delivery='observed');row['units']['collector']=state
   self.assertIn(project_source(row)['state'],('attention','unknown'));self.assertEqual(project_source(row)['delivery'],'unconfirmed')
 def test_transitions_preserve_unconfirmed_delivery(self):
  for transition,expected in [('activating','starting'),('deactivating','stopping')]:
   row=active();row['units']['runtime']=transition;self.assertEqual(project_source(row)['state'],expected)
 def test_gap_capacity_and_no_gap_have_separate_meanings(self):
  for field in ('gap','capacity'):
   row=active(delivery='observed');row[field]=True;self.assertEqual(project_source(row)['state'],'attention')
  row=project_source(active(gap=False));self.assertEqual(row['state'],'delivery_unconfirmed');self.assertIs(row['gap'],False)
 def test_old_gap_is_not_current_when_stopped(self):
  row=project_source(source(gap=True,capacity=True,delivery='observed'));self.assertEqual(row['state'],'stopped');self.assertIsNone(row['gap']);self.assertIsNone(row['capacity']);self.assertEqual(row['delivery'],'unconfirmed')
 def test_unsupported_source_with_running_components_is_unknown(self):
  self.assertEqual(project_source(source('journal_auth',supported=False))['state'],'unsupported')
  row=active();row['supported']=False;self.assertEqual(project_source(row)['state'],'unknown')
 def test_deadline_boundary_negative_and_nonfinite_are_stale(self):
  self.assertEqual(presentation(sample(),29.999),'stopped')
  for age in (30,100,-1,float('inf'),float('nan'),True):self.assertEqual(presentation(sample(),age),'stale')
 def test_one_unknown_source_is_not_hidden_by_delivery_elsewhere(self):
  value=sample(active(delivery='observed'));value['sources'][0]['state']='unknown';self.assertEqual(presentation(value,0),'unknown')
 def test_closed_metadata_types_unknown_fields_and_source_inventory(self):
  for edit in (lambda v:v.update(extra=True),lambda v:v.update(id=[]),lambda v:v.update(selected=1),lambda v:v.update(gap=0),lambda v:v['units'].update(collector='running'),lambda v:v.update(ownership=[])):
   row=source();edit(row)
   with self.subTest(row=row),self.assertRaises(InvalidStatus):project_source(row)
  with self.assertRaises(InvalidStatus):build_preview([source(),source(),source()],STAMP)
  with self.assertRaises(InvalidStatus):build_preview([source('audit_exec'),source('journal_auth'),source()],'invalid')
 def test_all_unsupported_is_not_a_stopped_collection_verdict(self):
  value=build_preview([source(name,supported=False,preflight='unsupported') for name in ('audit_exec','journal_auth','proc_lifecycle')],STAMP)
  self.assertEqual(presentation(value,0),'unsupported')
 def test_projection_does_not_mutate_or_export_internal_evidence(self):
  values=[source('audit_exec'),source('journal_auth'),source()];before=copy.deepcopy(values);value=build_preview(values,STAMP)
  self.assertEqual(values,before);self.assertNotIn('units',value['sources'][0]);self.assertNotIn('ownership',value['sources'][0])

if __name__=='__main__':unittest.main()
