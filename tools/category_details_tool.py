"""Tool for fetching AMTB category details."""
import requests
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amtb_schemas import SubCategory, AMTBCategoryDetails, AMTBCategoryDetailsResponse, AMTBCategoryDetailsErrorResponse


def get_amtb_category_details(amtb_id: str) -> dict:
    """Fetch detailed information for a specific AMTB category."""
    try:
        response = requests.get(f'https://www.amtb.tw/v2/newcategory/{amtb_id}')
        response.raise_for_status()
        raw_data = response.json()

        subcategories: List[SubCategory] = []
        if isinstance(raw_data, list):
            for item in raw_data:
                subcategories.append(SubCategory(
                    id=item.get("id"),
                    name=item.get("name"),
                    description=item.get("description"),
                    icon=item.get("icon"),
                    url=item.get("url"),
                    metadata=item
                ))
            details = AMTBCategoryDetails(
                id=amtb_id,
                subcategories=subcategories,
                metadata={"items": raw_data}
            )
        elif isinstance(raw_data, dict):
            details = AMTBCategoryDetails(
                id=raw_data.get("id", amtb_id),
                name=raw_data.get("name"),
                description=raw_data.get("description"),
                icon=raw_data.get("icon"),
                metadata=raw_data
            )
            items = raw_data.get("items") or raw_data.get("data") or []
            if items and isinstance(items, list):
                for item in items:
                    subcategories.append(SubCategory(
                        id=item.get("id"),
                        name=item.get("name"),
                        description=item.get("description"),
                        icon=item.get("icon"),
                        url=item.get("url"),
                        metadata=item
                    ))
                details.subcategories = subcategories
        else:
            details = AMTBCategoryDetails(
                id=amtb_id,
                metadata={"raw": str(raw_data)}
            )

        return AMTBCategoryDetailsResponse(
            status="success",
            amtb_id=amtb_id,
            category=details,
            raw_data=raw_data
        ).model_dump()

    except requests.exceptions.RequestException as e:
        return AMTBCategoryDetailsErrorResponse(
            status="error",
            amtb_id=amtb_id,
            error_type="request_error",
            error_message=str(e)
        ).model_dump()
    except Exception as e:
        return AMTBCategoryDetailsErrorResponse(
            status="error",
            amtb_id=amtb_id,
            error_type="parsing_error",
            error_message=str(e)
        ).model_dump()
