#!/usr/bin/env python3
"""Non-executing broker review core. No privilege or authorization claims."""
import importlib.util
import hmac
from pathlib import Path
s=importlib.util.spec_from_file_location("request",Path(__file__).with_name("store-request.py"))
request=importlib.util.module_from_spec(s)
s.loader.exec_module(request)
def review(data,preflight):
    result={"schema":"fp360.broker-review.v1","review_passed":False,"installation_enabled":False,"applied":False}
    try:
        submitted=request.validate(data)
        fresh=request.from_preflight(preflight(submitted["package"]))
        if fresh["package"]!=submitted["package"] or not hmac.compare_digest(fresh["plan_digest"],submitted["plan_digest"]):
            result["reason"]="plan-changed"
        else:
            result["review_passed"]=True
            result["reason"]="matching-plan"
    except (ValueError,KeyError,TypeError,OSError) as exc:
        result["reason"]="review-rejected"
    return result
