from crewai.tools import tool
import json

@tool("Statistical Analyser Tool")
def statistical_analyser_tool(data: str) -> str:
    """
    Performs statistical analysis on a provided JSON array of numbers.
    Useful for calculating standard deviations, baselines, variances, and detecting anomalies.
    Input should be a JSON array of numeric values.
    """
    try:
        values = json.loads(data)
        if not isinstance(values, list) or not all(isinstance(x, (int, float)) for x in values):
            return json.dumps({"error": "Input must be a valid JSON array of numbers."})
            
        if len(values) == 0:
            return json.dumps({"error": "Array is empty."})
            
        n = len(values)
        mean = sum(values) / n
        variance = sum((x - mean) ** 2 for x in values) / n
        std_dev = variance ** 0.5
        
        # Simple anomaly detection: items > 2 std_devs from mean
        anomalies = [x for x in values if abs(x - mean) > (2 * std_dev)]
        
        return json.dumps({
            "count": n,
            "mean": round(mean, 4),
            "variance": round(variance, 4),
            "std_dev": round(std_dev, 4),
            "min": min(values),
            "max": max(values),
            "potential_anomalies": anomalies
        }, indent=2)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON format provided."})
    except Exception as e:
        return json.dumps({"error": str(e)})
