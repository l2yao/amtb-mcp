"""Tool for downloading AMTB text resources."""
import base64
import requests
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amtb_schemas import AMTBTextResource, AMTBDownloadResourceResponse, AMTBDownloadResourceErrorResponse


def download_amtb_text_resource(menu_id: str, number: int, extension: str = "doc") -> dict:
    """Download a text resource from AMTB."""
    if not isinstance(number, int) or number < 1:
        return AMTBDownloadResourceErrorResponse(
            status="error",
            menu_id=menu_id,
            number=number,
            extension=extension,
            error_type="validation_error",
            error_message="Number must be a positive integer"
        ).model_dump()

    if extension.lower() not in ("doc", "pdf"):
        return AMTBDownloadResourceErrorResponse(
            status="error",
            menu_id=menu_id,
            number=number,
            extension=extension,
            error_type="validation_error",
            error_message="Extension must be 'doc' or 'pdf'"
        ).model_dump()

    fmt = str(number).zfill(4)
    ext = extension.lower()
    url = f"https://ft.amtb.cn/ft.php?sn={menu_id}-{fmt}&docstype={ext}"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()

        resource = AMTBTextResource(
            menu_id=menu_id,
            number=number,
            format_number=fmt,
            extension=ext,
            url=url,
            filename=f"{menu_id}-{fmt}.{ext}",
            metadata={"content_type": resp.headers.get("content-type")}
        )

        content_b64 = base64.b64encode(resp.content).decode('utf-8')

        return AMTBDownloadResourceResponse(
            status="success",
            menu_id=menu_id,
            number=number,
            extension=ext,
            resource=resource,
            download_url=url,
            content=content_b64
        ).model_dump()

    except requests.exceptions.RequestException as e:
        return AMTBDownloadResourceErrorResponse(
            status="error",
            menu_id=menu_id,
            number=number,
            extension=ext,
            error_type="request_error",
            error_message=str(e)
        ).model_dump()
    except Exception as e:
        return AMTBDownloadResourceErrorResponse(
            status="error",
            menu_id=menu_id,
            number=number,
            extension=ext,
            error_type="processing_error",
            error_message=str(e)
        ).model_dump()
