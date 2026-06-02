import csv
from io import TextIOWrapper
import os

from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings
from django.contrib import messages

from weasyprint import HTML

from .models import Patient, Variant
from .utils import log_action


# ======================================================
# ROLE CHECK HELPERS
# ======================================================
def is_admin(user):
    return user.groups.filter(name="Admin").exists() or user.is_superuser


def is_labstaff(user):
    return user.groups.filter(name="LabStaff").exists()


def is_clinician(user):
    return user.groups.filter(name="Clinician").exists()


def is_auditor(user):
    return user.groups.filter(name="Auditor").exists()


# ======================================================
# PATIENT SEARCH (ALL ROLES)
# ======================================================
@login_required
def search(request):
    qs = Patient.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    clinician = request.GET.get("clinician", "").strip()
    disease = request.GET.get("disease", "").strip()

    if q:
        qs = qs.filter(Q(sample_id__icontains=q) | Q(name__icontains=q))

    if clinician:
        qs = qs.filter(clinician__icontains=clinician)

    if disease:
        qs = qs.filter(disease__icontains=disease)

    try:
        per_page = int(request.GET.get("per_page", 5))
    except ValueError:
        per_page = 5

    paginator = Paginator(qs, per_page)
    patients = paginator.get_page(request.GET.get("page", 1))

    # 🔥 PIE CHART DATA
    diseases = ["ASD", "EEP", "MD", "WD"]
    chart_data = []

    for d in diseases:
        total = Patient.objects.filter(disease=d).count()
        completed = Patient.objects.filter(
            disease=d,
            analysis_completed=True
        ).count()

        pending = total - completed

        chart_data.append({
            "disease": d,
            "completed": completed,
            "pending": pending,
        })

    context = {
        "patients": patients,
        "per_page": per_page,
        "q": q,
        "clinician": clinician,
        "disease": disease,

        "can_upload_tsv": is_admin(request.user) or is_labstaff(request.user),
        "can_download_pdf": is_admin(request.user) or is_clinician(request.user),

        "chart_data": chart_data,
    }

    log_action(request, "Viewed patient search")
    return render(request, "patients/search.html", context)


# ======================================================
# PDF VIEW / DOWNLOAD
# ======================================================
@login_required
def patient_pdf(request, pk):
    if not (is_admin(request.user) or is_clinician(request.user)):
        return HttpResponseForbidden("You are not allowed")

    patient = get_object_or_404(Patient, pk=pk)
    variant = patient.variants.first()

    sample_id = patient.sample_id

    def image_path(folder):
        path = os.path.join(settings.MEDIA_ROOT, folder, f"{sample_id}.png")
        return f"file:///{path}" if os.path.exists(path) else None

    # ✅ FIXED REFERENCES SPLIT (using ">")
    raw_refs = patient.references or ""
    references_list = [ref.strip() for ref in raw_refs.split(">") if ref.strip()]

    context = {
        "patient": patient,
        "variant": variant,
        "references_list": references_list,
        "igv_image": image_path("igv"),
        "sanger_image": image_path("sanger"),
        "pedigree_image": image_path("pedigree"),
    }

    html_string = render_to_string(
        "patients/report_template.html",
        context,
        request=request,
    )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{patient.sample_id}_report.pdf"'

    HTML(
        string=html_string,
        base_url=str(settings.BASE_DIR)
    ).write_pdf(response)

    log_action(request, "Viewed patient PDF", patient)
    return response


# ======================================================
# TSV UPLOAD (WORKING VERSION)
# ======================================================
@login_required
def upload_patient_tsv(request):
    if not (is_admin(request.user) or is_labstaff(request.user)):
        return HttpResponseForbidden("You are not allowed")

    if request.method == "POST":
        tsv_file = request.FILES.get("tsv_file")

        if not tsv_file:
            return HttpResponse("No file uploaded", status=400)

        file = TextIOWrapper(tsv_file.file, encoding="utf-8")
        reader = csv.DictReader(file, delimiter="\t")

        for row in reader:

            # =========================
            # PATIENT
            # =========================
            patient, created = Patient.objects.update_or_create(
                sample_id=row.get("Sample ID", ""),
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

            # =========================
            # VARIANTS
            # =========================
            genes = row.get("Gene", "").split("\n")
            variants = row.get("Variant", "").split("\n")
            zygosities = row.get("Zygosity", "").split("\n")
            classifications = row.get("Classification", "").split("\n")
            diseases = row.get("Disease/Trait", "").split("\n")
            inheritances = row.get("Inheritance of Variant", "").split("\n")

            for i in range(len(genes)):
                gene = genes[i].strip()

                if not gene:
                    continue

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

        messages.success(request, "TSV uploaded successfully ✅")
        log_action(request, "Uploaded patient TSV")

        return redirect("patient_search")

    return render(request, "patients/upload_tsv.html")


# ======================================================
# SIMPLE SEARCH PAGE (ALT)
# ======================================================
@login_required
def patient_search(request):
    context = {
        "can_upload_tsv": request.user.has_perm("patients.add_patient"),
        "can_download_pdf": request.user.has_perm("patients.download_patient_pdf"),
    }
    return render(request, "search.html", context)