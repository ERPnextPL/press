from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from frappe.tests.utils import FrappeTestCase

from press.press.doctype.deploy_candidate.docker_output_parsers import ValidationOutputParser


class TestValidationOutputParser(FrappeTestCase):
	def setUp(self):
		self.parser = ValidationOutputParser(MagicMock())
		self.job = MagicMock(status="Failure")

	def _parse_with_validation_step(self, status: str, data: dict):
		step_fields = {"status": status, "data": json.dumps(data)}
		with patch.object(
			ValidationOutputParser,
			"_get_agent_step",
			side_effect=lambda job, step_name, field=None, as_dict=False: step_fields[field],
		):
			return self.parser.parse_validation_output_and_update_step(self.job)

	def test_job_failure_after_successful_validation_is_not_reported_as_validation_failure(self):
		self.assertFalse(self._parse_with_validation_step("Success", {}))

	def test_failed_validation_with_empty_data_is_not_raised_as_bare_exception(self):
		self.assertFalse(self._parse_with_validation_step("Failure", {}))

	def test_failed_validation_raises_the_reported_reason(self):
		with self.assertRaises(Exception) as context:
			self._parse_with_validation_step("Failure", {"error": "frappe version mismatch"})
		self.assertEqual(context.exception.args, ("frappe version mismatch",))
