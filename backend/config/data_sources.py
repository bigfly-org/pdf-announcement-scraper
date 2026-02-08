"""Data source configurations for the announcement system."""

from backend.config.settings import CNINFO_BASE_URL

DATA_SOURCES: dict = {
    "refinancing": {
        "id": "refinancing",
        "name": "再融资/重大资产重组/转板PDF公告",
        "page_url": f"{CNINFO_BASE_URL}/#/interface?packageId=207&apiId=f2504b377ed84edf98e5727a324be179",
        "api_pattern": "/api/info/p_info3125t",
        "enabled": True,
        "rate_limit": {"min_delay": 1.0, "max_delay": 2.0},
    },
    "listing": {
        "id": "listing",
        "name": "深沪北上市公司PDF公告",
        "page_url": f"{CNINFO_BASE_URL}/#/interface?packageId=207&apiId=341141e24b3e413a9ef12d60675e21e2",
        "api_pattern": "/api/info/p_info3085t",
        "enabled": True,
        "rate_limit": {"min_delay": 1.0, "max_delay": 2.0},
    },
}
