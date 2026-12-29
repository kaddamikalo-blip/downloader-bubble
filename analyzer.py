import json
from datetime import datetime


class RealTimeConstraintAnalyzer:
    def __init__(self, rules_config):
        self.rules = rules_config

    def analyze_packet(self, raw_data):
        timestamp = datetime.now().isoformat(timespec="milliseconds")
        extracted_info = {
            "timestamp": timestamp,
            "valid_constraints": [],
            "violated_constraints": [],
            "inferences": [],
        }

        # Safe normalization
        if isinstance(raw_data, str):
            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                return {"error": "تنسيق البيانات غير صالح (ليست JSON)", "timestamp": timestamp}
        elif isinstance(raw_data, (dict, list)):
            data = raw_data
        else:
            return {"error": "نوع البيانات غير مدعوم", "timestamp": timestamp}

        for field, rule in self.rules.items():
            value = self._get_nested_value(data, field)

            if value is None:
                if rule.get("required", False):
                    extracted_info["violated_constraints"].append(
                        f"الحقل الإلزامي '{field}' مفقود"
                    )
                continue

            expected_type = rule.get("type")
            if expected_type:
                # bool is a subclass of int in Python: guard explicitly
                if isinstance(expected_type, tuple):
                    if not any(self._is_type_match(value, t) for t in expected_type):
                        extracted_info["violated_constraints"].append(
                            f"خطأ في نوع '{field}': متوقع {self._type_names(expected_type)}"
                        )
                        continue
                elif not self._is_type_match(value, expected_type):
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
                    template = rule["on_valid"]
                    # Support both {val} and {field}
                    try:
                        extracted_info["inferences"].append(
                            template.format(val=value, field=field)
                        )
                    except (KeyError, IndexError):
                        extracted_info["inferences"].append(template)

        return extracted_info

    @staticmethod
    def _get_nested_value(data, path):
        keys = path.split(".")
        current = data
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        return current

    @staticmethod
    def _is_type_match(value, expected_type):
        if expected_type is int and isinstance(value, bool):
            return False
        return isinstance(value, expected_type)

    @staticmethod
    def _type_names(expected_type):
        return " أو ".join(t.__name__ for t in expected_type)
