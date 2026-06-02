import os
import base64

from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import permission_required
from weasyprint import HTML

from .models import Patient, Variant
from .utils import log_action


def image_to_base64(folder, filename):
    """
    Search for png/jpg/jpeg inside MEDIA_ROOT/folder/
    and return base64 string if found
    """
    for ext in ["png", "jpg", "jpeg"]:
        path = os.path.join(settings.MEDIA_ROOT, folder, f"{filename}.{ext}")
        if os.path.exists(path):
            with open(path, "rb") as img:
                return base64.b64encode(img.read()).decode("utf-8")
    return None


@permission_required("patients.view_patient", raise_exception=True)
def patient_pdf(request, patient_id):
    patient = Patient.objects.get(id=patient_id)
    variant = Variant.objects.filter(patient=patient).first()

    # -------- LOAD IMAGES --------
    sanger_image_base64 = image_to_base64("sanger", patient.sample_id)
    igv_image_base64 = image_to_base64("igv", patient.sample_id)
    pedigree_image_base64 = image_to_base64("pedigree", patient.sample_id)

    # -------- AUDIT LOG --------
    log_action(
        request=request,
        action="Downloaded patient PDF",
        patient=patient
    )

    # -------- RENDER HTML --------
    html_string = render_to_string(
        "patients/report_template.html",
        {
            "patient": patient,
            "variant": variant,
            "sanger_image_base64": sanger_image_base64,
            "igv_image_base64": igv_image_base64,
            "pedigree_image_base64": pedigree_image_base64,
        }
    )

    # -------- PDF RESPONSE --------
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'inline; filename="{patient.sample_id}.pdf"'
    )

    HTML(
        string=html_string,
        base_url=request.build_absolute_uri("/")
    ).write_pdf(response)

    return response
