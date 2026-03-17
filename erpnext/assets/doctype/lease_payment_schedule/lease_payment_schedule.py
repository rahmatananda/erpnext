# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class LeasePaymentSchedule(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		actual_payment: DF.Currency
		amount: DF.Currency
		closing_balance: DF.Currency
		cumulative_deferred: DF.Currency
		deferred_rent: DF.Currency
		interest: DF.Currency
		is_posted: DF.Check
		journal_entry: DF.Link | None
		opening_balance: DF.Currency
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		payment_amount: DF.Currency
		payment_date: DF.Date
		principal_amount: DF.Currency
		straight_line_expense: DF.Currency
		superseded: DF.Check
	# end: auto-generated types

	pass
