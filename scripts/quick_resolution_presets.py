import gradio as gr

from modules import scripts


PRESET_GROUPS = (
    (
        "1M",
        (
            (768, 1344),
            (832, 1216),
            (896, 1152),
            (1024, 1024),
            (1344, 768),
            (1216, 832),
            (1152, 896),
        ),
    ),
    (
        "2M",
        (
            (1152, 2016),
            (1248, 1824),
            (1344, 1728),
            (1536, 1536),
            (2016, 1152),
            (1824, 1248),
            (1728, 1344),
        ),
    ),
)


class QuickResolutionPresets(scripts.Script):
    sorting_priority = 100

    def __init__(self):
        self.buttons_by_tab = {}
        self.width_by_tab = {}
        self.height_by_tab = {}
        self.wired_tabs = set()

    def title(self):
        return "Quick Resolution Presets"

    def show(self, is_img2img):
        return scripts.AlwaysVisible

    def ui(self, is_img2img):
        tab = "img2img" if is_img2img else "txt2img"
        self.buttons_by_tab[tab] = []

        with gr.Accordion(
            label="Quick Resolution Presets",
            open=True,
            elem_id=f"quick_resolution_presets_{tab}",
        ):
            for group_name, presets in PRESET_GROUPS:
                with gr.Row(elem_classes=["quick-resolution-presets-row"]):
                    gr.HTML(
                        value=f'<div class="quick-resolution-presets-label">{group_name}</div>',
                        elem_classes=["quick-resolution-presets-label-wrap"],
                    )

                    for width, height in presets:
                        button = gr.Button(
                            value=f"{width}x{height}",
                            elem_id=f"quick_resolution_presets_{tab}_{width}x{height}",
                            elem_classes=["quick-resolution-presets-button"],
                        )
                        self.buttons_by_tab[tab].append((button, width, height))

        self._try_wire_buttons(tab)
        return []

    def after_component(self, component, **kwargs):
        elem_id = kwargs.get("elem_id") or getattr(component, "elem_id", None)

        if elem_id == "txt2img_width":
            self.width_by_tab["txt2img"] = component
            self._try_wire_buttons("txt2img")
        elif elem_id == "txt2img_height":
            self.height_by_tab["txt2img"] = component
            self._try_wire_buttons("txt2img")
        elif elem_id == "img2img_width":
            self.width_by_tab["img2img"] = component
            self._try_wire_buttons("img2img")
        elif elem_id == "img2img_height":
            self.height_by_tab["img2img"] = component
            self._try_wire_buttons("img2img")

    def _try_wire_buttons(self, tab):
        if tab in self.wired_tabs:
            return

        width_component = self.width_by_tab.get(tab)
        height_component = self.height_by_tab.get(tab)
        buttons = self.buttons_by_tab.get(tab)

        if width_component is None or height_component is None or not buttons:
            return

        for button, width, height in buttons:
            button.click(
                fn=lambda width=width, height=height: (width, height),
                outputs=[width_component, height_component],
                show_progress=False,
                queue=False,
            )

        self.wired_tabs.add(tab)
