"""Drug information tool using the free OpenFDA API (M8 - tool calling)."""

import httpx
from typing import Dict, Any, Optional
from app.observability.logger import logger
from app.observability.tracer import trace_method

OPENFDA_BASE_URL = "https://api.fda.gov/drug/label.json"


class DrugLookupTool:
    """Tool to look up drug information from the free OpenFDA API (M8)."""

    @trace_method("drug_lookup")
    async def lookup(self, drug_name: str) -> Dict[str, Any]:
        """Look up a drug by name and return structured information."""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    OPENFDA_BASE_URL,
                    params={"search": f"openfda.brand_name:{drug_name}", "limit": 1}
                )

                if response.status_code == 404:
                    # Try generic name
                    response = await client.get(
                        OPENFDA_BASE_URL,
                        params={"search": f"openfda.generic_name:{drug_name}", "limit": 1}
                    )

                if response.status_code == 200:
                    data = response.json()
                    results = self._parse_drug_data(data, drug_name)
                    return results
                else:
                    logger.warning("OpenFDA returned status {status} for drug {drug}",
                                   status=response.status_code, drug=drug_name)
                    return {
                        "found": False,
                        "drug_name": drug_name,
                        "error": f"Could not find information for {drug_name}",
                    }

        except Exception as e:
            logger.error("Drug lookup failed for {drug}: {error}", drug=drug_name, error=str(e))
            return {"found": False, "drug_name": drug_name, "error": str(e)}

    def _parse_drug_data(self, data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Parse OpenFDA response into structured format."""
        results = data.get("results", [])
        if not results:
            return {"found": False, "drug_name": query}

        drug = results[0]
        openfda = drug.get("openfda", {})

        return {
            "found": True,
            "drug_name": query,
            "brand_name": openfda.get("brand_name", [query])[0] if openfda.get("brand_name") else query,
            "generic_name": openfda.get("generic_name", ["Not available"])[0] if openfda.get("generic_name") else "Not available",
            "manufacturer": openfda.get("manufacturer_name", ["Unknown"])[0] if openfda.get("manufacturer_name") else "Unknown",
            "purpose": drug.get("purpose", ["Not specified"])[0] if drug.get("purpose") else "Not specified",
            "warnings": drug.get("warnings", ["No specific warnings found"])[0] if drug.get("warnings") else "No specific warnings found",
            "side_effects": drug.get("adverse_reactions", ["See warnings"])[0] if drug.get("adverse_reactions") else "See warnings",
            "dosage": drug.get("dosage_and_administration", ["Follow doctor's instructions"])[0] if drug.get("dosage_and_administration") else "Follow doctor's instructions",
        }

    def get_tool_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for this tool (M8)."""
        return {
            "type": "function",
            "function": {
                "name": "lookup_drug",
                "description": "Look up information about a medication or drug including uses, side effects, and warnings",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "drug_name": {
                            "type": "string",
                            "description": "The name of the drug to look up (brand or generic)"
                        }
                    },
                    "required": ["drug_name"]
                }
            }
        }


drug_lookup = DrugLookupTool()