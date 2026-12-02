import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORT_FEATURES = REPO_ROOT / "frontend" / "src" / "config" / "reportFeatures.js"
DOWNTIME_API = REPO_ROOT / "frontend" / "src" / "api" / "reports" / "equipmentDowntime.js"

_CATALOG_ENTRY = re.compile(
    r"\{\s*id: 'equipment-downtime'.*?\n\s*\},",
    re.DOTALL,
)


def test_equipment_downtime_report_center_registration():
    features = REPORT_FEATURES.read_text(encoding="utf-8")
    match = _CATALOG_ENTRY.search(features)
    assert match is not None, "REPORT_CATALOG 中缺少 equipment-downtime 配置块"
    block = match.group(0)
    assert "EquipmentDowntimeReportView.vue" in block
    assert "apiFile: 'equipmentDowntime.js'" in block
    assert "menu: true" in block
    assert "hub: true" in block
    assert "enabled: true" in block

    api = DOWNTIME_API.read_text(encoding="utf-8")
    assert "/api/reports/equipment-downtime/filters" in api
    assert "/api/reports/equipment-downtime?" in api
    assert "/api/reports/equipment-downtime/export?" in api