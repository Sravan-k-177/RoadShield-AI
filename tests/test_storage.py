import pytest
from roadshield.storage import location, root


def test_workspace_is_mounted_and_isolated():
    assert root().name.startswith("RoadShield_AI_Workspace_")
    assert location("results/check.json").parent.is_relative_to(root())


@pytest.mark.parametrize("unsafe",["../outside","/tmp/outside","data/../../outside"])
def test_path_traversal_rejected(unsafe):
    with pytest.raises(ValueError): location(unsafe)

