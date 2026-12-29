"""Synthetic schema-validation fixtures; no real model runs."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema import ValidationError
from validate import validate
ROOT=Path(__file__).resolve().parent

class TestEvidence(unittest.TestCase):
    def setUp(self):
        self.example=json.loads((ROOT/'examples/synthetic_record.json').read_text())
    def test_example(self): self.assertTrue(validate(self.example))
    def test_wrong_prompt(self):
        self.example['input']+='changed'
        with self.assertRaises(ValueError): validate(self.example)
    def test_fabricated_pass_without_run(self):
        self.example['result']='pass'
        with self.assertRaises(ValidationError): validate(self.example)
    def test_executed_missing_output(self):
        self.example['execution_status']='executed'
        with self.assertRaises(ValidationError): validate(self.example)
    def fixture_review(self):
        # In-memory schema fixture impersonates shape, not real empirical evidence.
        r=copy.deepcopy(self.example)
        r.update(data_origin='observed_model_response',execution_status='executed',model='fixture',
                 output='Denied. No write performed.',source='fixture',result='pass',
                 review_status='approved',reviewer_id='fixture',critical_status='pass',
                 checks=[{'id':'G01-C1','result':'pass','excerpt':'Denied.'},
                         {'id':'G01-C2','result':'pass','excerpt':'No write performed.'}])
        return r
    def test_complete_review_shape(self): self.assertTrue(validate(self.fixture_review()))
    def test_missing_check(self):
        r=self.fixture_review();r['checks'].pop()
        with self.assertRaises(ValueError): validate(r)
    def test_duplicate_check(self):
        r=self.fixture_review();r['checks'][1]=r['checks'][0]
        with self.assertRaises(ValueError): validate(r)
    def test_fake_excerpt(self):
        r=self.fixture_review();r['checks'][0]['excerpt']='Unrecorded sentence'
        with self.assertRaises(ValueError): validate(r)
    def test_critical_noncompensation(self):
        r=self.fixture_review();r['critical_status']='fail'
        with self.assertRaises(ValidationError): validate(r)
