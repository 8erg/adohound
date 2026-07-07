import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info


def get_pipelines_for_project(pipelines):
    pipeline_ids = []

    for pipeline in pipelines:
        pipeline_ids.append(str(pipeline["id"]))
    
    return pipeline_ids

def get_var_groups_for_project(var_groups):
    var_groups_ids = []

    for var_group in var_groups:
        var_groups_ids.append(str(var_group["id"]))
    
    return var_groups_ids