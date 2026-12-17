import frappe

from press.press.doctype.app_release.app_release import CRITICAL_RELEASE_RE, is_critical_message


def execute():
	"""Flag existing app releases whose commit message or tag looks like a security / critical fix."""
	releases = frappe.get_all(
		"App Release",
		filters={"is_critical": 0, "message": ("is", "set")},
		fields=["name", "message"],
	)
	for release in releases:
		if is_critical_message(release.message):
			frappe.db.set_value("App Release", release.name, "is_critical", 1, update_modified=False)

	for tag in frappe.get_all("App Tag", fields=["tag", "hash"]):
		if tag.tag and CRITICAL_RELEASE_RE.search(tag.tag):
			frappe.db.set_value(
				"App Release",
				{"hash": tag.hash, "is_critical": 0},
				"is_critical",
				1,
				update_modified=False,
			)
