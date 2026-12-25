import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "generate_year_pages", SCRIPT_DIR / "generate-year-pages.py"
)
GENERATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = GENERATOR
SPEC.loader.exec_module(GENERATOR)
attach_downloads_to_manual_card = GENERATOR.attach_downloads_to_manual_card
group_pdf_paths = GENERATOR.group_pdf_paths
pdf_download_link = GENERATOR.pdf_download_link


class YearPageWorksheetCardTests(unittest.TestCase):
    def test_colour_and_standard_variants_are_grouped(self):
        standard = Path(
            "worksheets/year-6/maths/"
            "year-6-maths-categorical-and-numerical-data-ac9m6st01-free-printable-worksheet.pdf"
        )
        colour = Path(
            "worksheets/year-6/maths/"
            "year-6-maths-categorical-and-numerical-data-worksheet-ac9m6st01-free-printable-colour.pdf"
        )

        groups = group_pdf_paths([standard, colour], "Year 6")

        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0]), {standard, colour})

    def test_missing_pdf_variant_is_added_to_existing_curated_card(self):
        standard = Path(
            "worksheets/year-6/maths/"
            "year-6-maths-adding-decimals-ac9m6n04-free-printable-worksheet.pdf"
        )
        existing_colour = (
            "worksheets/year-6/maths/"
            "year-6-maths-adding-decimals-worksheet-ac9m6n04-free-printable-colour.pdf"
        )
        html = (
            '<ul><li class="wcard"><div class="body">'
            '<h3>Adding Decimals</h3>'
            '<p class="card-actions">'
            f'<a href="{existing_colour}" download>Download PDF</a>'
            '</p></div></li></ul>'
        )

        updated, matched = attach_downloads_to_manual_card(
            html, "Adding Decimals", [standard]
        )

        self.assertTrue(matched)
        self.assertIn(standard.as_posix(), updated)
        self.assertIn("Download Standard PDF", updated)
        self.assertEqual(updated.count("<h3>Adding Decimals</h3>"), 1)

    def test_single_pdf_download_label_is_not_doubled(self):
        link = pdf_download_link(
            Path("worksheets/year-4/maths/year-4-maths-angles-worksheet.pdf")
        )

        self.assertIn("⬇ Download PDF</a>", link)
        self.assertNotIn("Download Download", link)

    def test_multiple_colour_pdf_download_label(self):
        link = pdf_download_link(
            Path(
                "worksheets/year-4/maths/"
                "year-4-maths-angles-worksheet-free-printable-colour.pdf"
            ),
            multiple=True,
        )

        self.assertIn("⬇ Download Colour PDF</a>", link)

    def test_multiple_standard_pdf_download_label(self):
        link = pdf_download_link(
            Path("worksheets/year-4/maths/year-4-maths-angles-worksheet.pdf"),
            multiple=True,
        )

        self.assertIn("⬇ Download Standard PDF</a>", link)


if __name__ == "__main__":
    unittest.main()
