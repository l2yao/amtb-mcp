"""Tool for fetching AMTB categories."""
import requests
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amtb_schemas import Category, AMTBCategoriesResponse, AMTBCategoriesErrorResponse


def get_amtb_categories(scope: str = "amtb") -> dict:
    """Fetch and return structured category data from AMTB."""
    try:
        response = requests.get(f'https://www.amtb.tw/v2/newcategory?scope={scope}')
        response.raise_for_status()
        raw_data = response.json()

        categories: List[Category] = []
        if isinstance(raw_data, list):
            for item in raw_data:
                categories.append(Category(
                    id=item.get("id"),
                    name=item.get("name"),
                    description=item.get("description"),
                    icon=item.get("icon"),
                    url=item.get("url"),
                    metadata=item
                ))
        elif isinstance(raw_data, dict):
            categories.append(Category(metadata=raw_data))

        return AMTBCategoriesResponse(
            status="success",
            scope=scope,
            categories=categories,
            total_count=len(categories),
            raw_data=raw_data
        ).model_dump()

    except requests.exceptions.RequestException as e:
        return AMTBCategoriesErrorResponse(
            status="error",
            scope=scope,
            error_type="request_error",
            error_message=str(e)
        ).model_dump()
    except Exception as e:
        return AMTBCategoriesErrorResponse(
            status="error",
            scope=scope,
            error_type="parsing_error",
            error_message=str(e)
        ).model_dump()
