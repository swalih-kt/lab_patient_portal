import csv
from django.core.management.base import BaseCommand
from patients.models import Patient, Variant


class Command(BaseCommand):
    help = "Import new structured patient TSV file"

    def add_arguments(self, parser):
        parser.add_argument("tsv_file", type=str)

    def handle(self, *args, **kwargs):
        tsv_file = kwargs["tsv_file"]

        with open(tsv_file, encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")

            for row in reader:

                # ✅ Create / Update Patient
                patient, created = Patient.objects.update_or_create(
                    sample_id=row["Sample ID"],
                    defaults={
                        "name": row.get("Name", ""),
                        "age": row.get("Age", ""),
                        "sex": row.get("Sex", ""),
                        "place": row.get("Place", ""),
                        "hospital": row.get("Place", ""),
                        "clinician": row.get("Referred by", ""),

                        "hospital_ref_id": row.get("Hospital Ref ID", ""),

                        "report_date": row.get("Reported on", ""),
                        "received_date": row.get("Date Received", ""),

                        "test_performed": row.get("TEST PERFORMED", ""),
                        "indication": row.get("INDICATION", ""),

                        "para_one": row.get("1st paragraph", ""),
                        "para_two": row.get("2nd paragraph", ""),
                        "recommendation": row.get("RECOMMENDATIONS", ""),

                        "methodology": row.get("TEST METHODOLOGY", ""),
                        "limitations": row.get("LIMITATIONS", ""),
                        "references": row.get("REFERENCES", ""),
                    }
                )

                # ✅ Handle MULTIPLE GENES safely
                genes = row.get("Gene", "").split("\n")
                variants = row.get("Variant", "").split("\n")
                zygosities = row.get("Zygosity", "").split("\n")
                classifications = row.get("Classification", "").split("\n")
                diseases = row.get("Disease/Trait", "").split("\n")
                inheritances = row.get("Inheritance of Variant", "").split("\n")

                for i in range(len(genes)):
                    gene = genes[i].strip()

                    if not gene:
                        continue  # skip empty rows

                    Variant.objects.update_or_create(
                        patient=patient,
                        gene=gene,
                        defaults={
                            "variant": variants[i].strip() if i < len(variants) else "",
                            "zygosity": zygosities[i].strip() if i < len(zygosities) else "",
                            "classification": classifications[i].strip() if i < len(classifications) else "",
                            "disease": diseases[i].strip() if i < len(diseases) else "",
                            "inheritance": inheritances[i].strip() if i < len(inheritances) else "",
                        }
                    )

        self.stdout.write(self.style.SUCCESS("✅ TSV import complete"))