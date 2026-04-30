"""
A2UI v0.9 message builder.

Actual v0.9 format (differs from spec doc):
- Component JSON: { "id": "x", "component": "Button", "child": "...", "action": {"event": {"name": "..."}} }
- DataModel: { "updateDataModel": { "surfaceId": "...", "path": "/", "value": {...} } }
- No "root" field in createSurface — root component must have id="root"
"""
import json
import uuid


CATALOG_ID = "https://a2ui.org/specification/v0_9/basic_catalog.json"


class SurfaceBuilder:
    def __init__(self, surface_id: str):
        self.surface_id = surface_id
        self.components: list[dict] = []
        self._data: dict | None = None

    def _uid(self, prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def text(self, content: str, variant: str = "body", cid: str | None = None) -> str:
        cid = cid or self._uid("t")
        self.components.append({"id": cid, "component": "Text", "text": content, "variant": variant})
        return cid

    def text_bound(self, path: str, variant: str = "body", cid: str | None = None) -> str:
        cid = cid or self._uid("t")
        self.components.append({"id": cid, "component": "Text", "text": {"path": path}, "variant": variant})
        return cid

    def button(self, label: str, action_name: str, variant: str = "default",
               action_context: dict | None = None, cid: str | None = None) -> str:
        cid = cid or self._uid("btn")
        label_id = self.text(label, cid=self._uid("lbl"))
        event: dict = {"name": action_name}
        if action_context:
            event["context"] = action_context
        self.components.append({
            "id": cid,
            "component": "Button",
            "child": label_id,
            "variant": variant,
            "action": {"event": event},
        })
        return cid

    def text_field(self, label: str, path: str, variant: str = "shortText", cid: str | None = None) -> str:
        cid = cid or self._uid("tf")
        self.components.append({
            "id": cid,
            "component": "TextField",
            "label": label,
            "value": {"path": path},
            "variant": variant,
        })
        return cid

    def checkbox(self, label: str, path: str, cid: str | None = None) -> str:
        cid = cid or self._uid("cb")
        self.components.append({
            "id": cid,
            "component": "CheckBox",
            "label": label,
            "value": {"path": path},
        })
        return cid

    def card(self, child_id: str, cid: str | None = None) -> str:
        cid = cid or self._uid("card")
        self.components.append({"id": cid, "component": "Card", "child": child_id})
        return cid

    def column(self, children: list[str], cid: str | None = None) -> str:
        cid = cid or self._uid("col")
        self.components.append({"id": cid, "component": "Column", "children": children})
        return cid

    def row(self, children: list[str], cid: str | None = None) -> str:
        cid = cid or self._uid("row")
        self.components.append({"id": cid, "component": "Row", "children": children})
        return cid

    def list_(self, children: list[str], cid: str | None = None) -> str:
        cid = cid or self._uid("list")
        self.components.append({"id": cid, "component": "List", "children": children})
        return cid

    def divider(self, cid: str | None = None) -> str:
        cid = cid or self._uid("div")
        self.components.append({"id": cid, "component": "Divider"})
        return cid

    def modal(self, trigger_id: str, content_id: str, cid: str | None = None) -> str:
        cid = cid or self._uid("modal")
        self.components.append({
            "id": cid,
            "component": "Modal",
            "trigger": trigger_id,
            "content": content_id,
        })
        return cid

    def set_root(self, component_id: str):
        """Rename the given component to 'root' (required entry point for A2uiSurface)."""
        for comp in self.components:
            if comp["id"] == component_id:
                comp["id"] = "root"
                for other in self.components:
                    for k, v in other.items():
                        if v == component_id:
                            other[k] = "root"
                        elif isinstance(v, list) and component_id in v:
                            other[k] = ["root" if x == component_id else x for x in v]
                break

    def set_data(self, data: dict):
        self._data = data

    def emit(self) -> list[str]:
        msgs = []
        msgs.append(json.dumps({
            "version": "v0.9",
            "createSurface": {
                "surfaceId": self.surface_id,
                "catalogId": CATALOG_ID,
            },
        }, ensure_ascii=False))
        msgs.append(json.dumps({
            "version": "v0.9",
            "updateComponents": {
                "surfaceId": self.surface_id,
                "components": self.components,
            },
        }, ensure_ascii=False))
        if self._data is not None:
            msgs.append(json.dumps({
                "version": "v0.9",
                "updateDataModel": {
                    "surfaceId": self.surface_id,
                    "path": "/",
                    "value": self._data,
                },
            }, ensure_ascii=False))
        return msgs
