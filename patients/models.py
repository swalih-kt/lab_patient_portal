from django.db import models
from django.contrib.auth.models import User


# ======================================================
# PATIENT MODEL
# ======================================================
class Patient(models.Model):
    sample_id = models.CharField(max_length=50, unique=True)
    report_id = models.CharField(max_length=50, blank=True, null=True)

    name = models.CharField(max_length=200)
    age = models.CharField(max_length=50)
    sex = models.CharField(max_length=10)

    DISEASE_CHOICES = [
        ("ASD", "Autism Spectrum Disorder"),
        ("EEP", "Early Epileptic Encephalopathy"),
        ("MD", "Metabolic Disorder"),
        ("WD", "Wilson Disease"),
    ]


    disease = models.CharField(
        max_length=1000,
        choices=DISEASE_CHOICES,
        blank=True,
        null=True
    )

    analysis_completed = models.BooleanField(
    default=False,
    help_text="Analysis completed or not"
    )
    clinician = models.CharField(max_length=200, blank=True, null=True)
    hospital = models.CharField(max_length=200, blank=True, null=True)
    place = models.CharField(max_length=200, blank=True, null=True)
    

    collection_date = models.CharField(max_length=50, blank=True, null=True)
    received_date = models.CharField(max_length=50, blank=True, null=True)
    report_date = models.CharField(max_length=50, blank=True, null=True)

    references = models.TextField(blank=True, null=True)
    limitations = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    indication = models.TextField(blank=True, null=True)
    para_one = models.TextField(blank=True, null=True)
    para_two = models.TextField(blank=True, null=True)
    interpretation = models.TextField(blank=True, null=True)
    recommendation = models.TextField(blank=True, null=True)
    methodology = models.TextField(blank=True, null=True)
    hospital_ref_id = models.CharField(max_length=100, blank=True, null=True)

    copy_number_variants = models.CharField(max_length=200, blank=True, null=True)
    test_performed = models.CharField(max_length=200, blank=True, null=True)

    # ✅ IMAGE FIELDS (HERE ONLY)
    igv_image = models.ImageField(upload_to="igv/", blank=True, null=True)
    sanger_image = models.ImageField(upload_to="sanger/", blank=True, null=True)
    pedigree_image = models.ImageField(upload_to="pedigree/", blank=True, null=True)

    class Meta:
        permissions = [
            ("download_patient_pdf", "Can download patient PDF"),
        ]

    def __str__(self):
        return f"{self.sample_id} - {self.name}"



# ======================================================
# VARIANT MODEL
# ======================================================
class Variant(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="variants"
    )

    gene = models.CharField(max_length=50)
    variant = models.CharField(max_length=1000, blank=True, null=True)

    zygosity = models.CharField(max_length=50, blank=True, null=True)
    classification = models.CharField(max_length=200, blank=True, null=True)
    disease = models.CharField(max_length=1000, blank=True, null=True)
    inheritance = models.CharField(max_length=200, blank=True, null=True)
    sanger_image = models.ImageField(
        upload_to="sanger/",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.gene} - {self.patient.sample_id}"


# ======================================================
# AUDIT LOG MODEL
# ======================================================
class AuditLog(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=255)

    patient = models.ForeignKey(
        Patient,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.timestamp} | {self.user} | {self.action}"
