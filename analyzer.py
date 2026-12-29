
import json
from datetime import datetime


class RealTimeConstraintAnalyzer:
    def __init__(self, rules_config):
        self.rules = rules_config

    def analyze_packet(self, raw_data):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        extracted_info = {
            "timestamp": timestamp,
            "valid_constraints": [],
            "violated_constraints": [],
            "inferences": [],
        }

        if isinstance(raw_data, str):
            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                return {"error": "تنسيق البيانات غير صالح (ليست JSON)"}
        else:
            data = raw_data

        for field, rule in self.rules.items():
            value = self._get_nested_value(data, field)

            if value is None:
                if rule.get("required", False):
                    extracted_info["violated_constraints"].append(
                        f"الحقل الإلزامي '{field}' مفقود"
                    )
                continue

            expected_type = rule.get("type")
            if expected_type and not isinstance(value, expected_type):
                extracted_info["violated_constraints"].append(
                    f"خطأ في نوع '{field}': متوقع {expected_type.__name__}"
                )
                continue

            min_val = rule.get("min")
            max_val = rule.get("max")

            if min_val is not None and value < min_val:
                extracted_info["violated_constraints"].append(
                    f"'{field}' ({value}) أقل من الحد الأدنى ({min_val})"
                )
                if "on_below_min" in rule:
                    extracted_info["inferences"].append(rule["on_below_min"])

            elif max_val is not None and value > max_val:
                extracted_info["violated_constraints"].append(
                    f"'{field}' ({value}) تجاوز الحد الأقصى ({max_val})"
                )
                if "on_above_max" in rule:
                    extracted_info["inferences"].append(rule["on_above_max"])

            else:
                extracted_info["valid_constraints"].append(f"{field}: {value}")
                if "on_valid" in rule:
                    extracted_info["inferences"].append(
                        rule["on_valid"].format(val=value)
                    )

        return extracted_info

    def _get_nested_value(self, data, path):
        keys = path.split(".")
        for key in keys:
            if isinstance(data, dict) and key in data:
                data = data[key]
            else:
                return None
        return data
        
