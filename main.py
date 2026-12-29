import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from analyzer import RealTimeConstraintAnalyzer

RULES_CONFIG = {
    "session.id": {
        "required": True,
        "type": str,
        "on_valid": "Active Session: {val}",
    },
    "metrics.rate": {
        "required": True,
        "type": (int, float),
        "min": 1.0,
        "max": 10.0,
        "on_valid": "Rate Normal ({val})",
        "on_above_max": "ALERT: Max Threshold Exceeded",
        "on_below_min": "ALERT: Below Min Threshold",
    },
    "latency_ms": {
        "required": False,
        "type": int,
        "max": 200,
        "on_above_max": "Network Delay Detected",
    },
}


class AnalyzerApp(App):
    def build(self):
        self.analyzer = RealTimeConstraintAnalyzer(RULES_CONFIG)
        layout = BoxLayout(orientation="vertical", padding=15, spacing=10)

        self.input_box = TextInput(
            text='{"session": {"id": "TX-99"}, "metrics": {"rate": 14.5}, "latency_ms": 250}',
            size_hint=(1, 0.35),
            multiline=True,
        )
        layout.add_widget(self.input_box)

        btn = Button(
            text="Analyze Packet Now",
            size_hint=(1, 0.15),
            background_color=(0.1, 0.6, 0.3, 1),
        )
        btn.bind(on_press=self.run_analysis)
        layout.add_widget(btn)

        scroll = ScrollView(size_hint=(1, 0.5))
        self.result_label = Label(
            text="Ready for real-time analysis...",
            size_hint_y=None,
            halign="left",
            valign="top",
        )
        self.result_label.bind(
            texture_size=lambda instance, value: setattr(instance, "height", value[1])
        )
        scroll.add_widget(self.result_label)
        layout.add_widget(scroll)

        return layout

    def run_analysis(self, instance):
        raw = self.input_box.text
        res = self.analyzer.analyze_packet(raw)
        self.result_label.text = json.dumps(res, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    AnalyzerApp().run()
  
