import frappe

from press.press.doctype.app_release.app_release import is_critical_message


def execute():
	"""Flag `chore(release)` app releases whose changelog has an explicit security entry."""
	releases = frappe.get_all(
		"App Release",
		filters={"is_critical": 0, "message": ("like", "chore%")},
		fields=["name", "message"],
	)
	for release in releases:
		if is_critical_message(release.message):
			frappe.db.set_value("App Release", release.name, "is_critical", 1, update_modified=False)
