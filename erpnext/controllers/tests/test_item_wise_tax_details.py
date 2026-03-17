import frappe
from frappe.tests.utils import FrappeTestCase


class TestTaxesAndTotals(FrappeTestCase):
	def setUp(self):
		self.doc = frappe.get_doc(
			{
				"doctype": "Sales Invoice",
				"customer": "_Test Customer",
				"company": "_Test Company",
				"currency": "INR",
				"conversion_rate": 1,
				"items": [
					{
						"item_code": "_Test Item",
						"qty": 1,
						"rate": 100,
						"income_account": "Sales - _TC",
						"expense_account": "Cost of Goods Sold - _TC",
						"cost_center": "_Test Cost Center - _TC",
					}
				],
				"taxes": [],
			}
		)

	def test_item_wise_tax_detail(self):
		# Test On Net Total
		self.doc.append(
			"taxes",
			{
				"charge_type": "On Net Total",
				"account_head": "_Test Account VAT - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "VAT",
				"rate": 10,
			},
		)

		# Test On Previous Row Amount
		self.doc.append(
			"taxes",
			{
				"charge_type": "On Previous Row Amount",
				"account_head": "_Test Account Service Tax - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "Service Tax",
				"rate": 14,
				"row_id": 1,
			},
		)

		# Test On Previous Row Total
		self.doc.append(
			"taxes",
			{
				"charge_type": "On Previous Row Total",
				"account_head": "_Test Account Customs Duty - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "Customs Duty",
				"rate": 5,
				"row_id": 2,
			},
		)

		# Test On Item Quantity
		self.doc.append(
			"taxes",
			{
				"charge_type": "On Item Quantity",
				"account_head": "_Test Account Shipping Charges - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "Shipping",
				"rate": 50,
			},
		)
		self.doc.save()

		expected_values = [
			{
				"item_row": self.doc.items[0].name,
				"tax_row": self.doc.taxes[0].name,
				"rate": 10.0,
				"amount": 10.0,
				"taxable_amount": 100.0,
			},
			{
				"item_row": self.doc.items[0].name,
				"tax_row": self.doc.taxes[1].name,
				"rate": 14.0,
				"amount": 1.4,
				"taxable_amount": 10.0,
			},
			{
				"item_row": self.doc.items[0].name,
				"tax_row": self.doc.taxes[2].name,
				"rate": 5.0,
				"amount": 5.57,
				"taxable_amount": 111.4,
			},
			{
				"item_row": self.doc.items[0].name,
				"tax_row": self.doc.taxes[3].name,
				"rate": 50.0,
				"amount": 50.0,
				"taxable_amount": 0.0,
			},
		]

		actual_values = [
			{
				"item_row": row.item_row,
				"tax_row": row.tax_row,
				"rate": row.rate,
				"amount": row.amount,
				"taxable_amount": row.taxable_amount,
			}
			for row in self.doc.item_wise_tax_details
		]

		self.assertEqual(actual_values, expected_values)

	def test_not_applicable_tax_in_item_tax_template(self):
		"""Test that items with 'not applicable' tax don't contribute to net amount of that tax."""
		template_7pct = frappe.get_doc(
			{
				"doctype": "Item Tax Template",
				"title": "_Test VAT 7% Template",
				"company": "_Test Company",
				"taxes": [
					{
						"tax_type": "_Test Account VAT - _TC",
						"tax_rate": 7,
					},
					{
						"tax_type": "_Test Account Service Tax - _TC",
						"tax_rate": 0,
						"not_applicable": 1,
					},
				],
			}
		).insert(ignore_if_duplicate=True)

		template_19pct = frappe.get_doc(
			{
				"doctype": "Item Tax Template",
				"title": "_Test VAT 19% Template",
				"company": "_Test Company",
				"taxes": [
					{
						"tax_type": "_Test Account VAT - _TC",
						"tax_rate": 0,
					},
					{
						"tax_type": "_Test Account Service Tax - _TC",
						"tax_rate": 19,
					},
				],
			}
		).insert(ignore_if_duplicate=True)

		self.doc.items[0].item_tax_template = template_7pct.name

		self.doc.append(
			"items",
			{
				"item_code": "_Test Item",
				"qty": 1,
				"rate": 100,
				"income_account": "Sales - _TC",
				"expense_account": "Cost of Goods Sold - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"item_tax_template": template_19pct.name,
			},
		)

		self.doc.append(
			"taxes",
			{
				"charge_type": "On Net Total",
				"account_head": "_Test Account VAT - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "VAT 7%",
				"rate": 7,
			},
		)

		self.doc.append(
			"taxes",
			{
				"charge_type": "On Net Total",
				"account_head": "_Test Account Service Tax - _TC",
				"cost_center": "_Test Cost Center - _TC",
				"description": "VAT 19%",
				"rate": 19,
			},
		)

		self.doc.save()

		# VAT 7%: Both items contribute (Item 2 has 0% rate, not "not applicable")
		self.assertEqual(self.doc.taxes[0].net_amount, 200.0)
		# Service Tax 19%: Only Item 2 contributes (Item 1 has not_applicable)
		self.assertEqual(self.doc.taxes[1].net_amount, 100.0)

		expected_values = [
			{
				"item_row": self.doc.items[0].name,
				"tax_row": self.doc.taxes[0].name,
				"rate": 7.0,
				"amount": 7.0,
				"taxable_amount": 100.0,
			},
			{
				"item_row": self.doc.items[1].name,
				"tax_row": self.doc.taxes[0].name,
				"rate": 0.0,
				"amount": 0.0,
				"taxable_amount": 100.0,
			},
			{
				"item_row": self.doc.items[1].name,
				"tax_row": self.doc.taxes[1].name,
				"rate": 19.0,
				"amount": 19.0,
				"taxable_amount": 100.0,
			},
		]

		actual_values = [
			{
				"item_row": row.item_row,
				"tax_row": row.tax_row,
				"rate": row.rate,
				"amount": row.amount,
				"taxable_amount": row.taxable_amount,
			}
			for row in self.doc.item_wise_tax_details
		]

		self.assertEqual(actual_values, expected_values)
