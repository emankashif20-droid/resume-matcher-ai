
import pytest

from matcher.taxonomy.normalizer import extract_skills


def test_python_detection():
    result = extract_skills("I use Python")
    assert "python" in result["canonical_skills"]


def test_python_alias():
    result = extract_skills("I use python3")
    assert "python" in result["canonical_skills"]


def test_nodejs_detection():
    result = extract_skills("I develop with Node.js")
    assert "nodejs" in result["canonical_skills"]


def test_react_detection():
    result = extract_skills("I build apps using React")
    assert "react" in result["canonical_skills"]


def test_cpp_detection():
    result = extract_skills("I know C++")
    assert "cpp" in result["canonical_skills"]


def test_csharp_detection():
    result = extract_skills("I use C#")
    assert "csharp" in result["canonical_skills"]


def test_dotnet_detection():
    result = extract_skills("Experience with .NET")
    assert "dotnet" in result["canonical_skills"]


def test_sklearn_detection():
    result = extract_skills("Machine learning with sklearn")
    assert "scikit-learn" in result["canonical_skills"]


def test_go_false_positive():
    result = extract_skills("I use Google Sheets")
    assert "go" not in result["canonical_skills"]


def test_r_false_positive():
    result = extract_skills("I develop with React")
    assert "r" not in result["canonical_skills"]


def test_empty_text():
    result = extract_skills("")
    assert result["canonical_skills"] == []


def test_duplicate_skills():
    result = extract_skills("Python and Python3 and Python")
    assert result["canonical_skills"].count("python") == 1


def test_multiple_skills():
    result = extract_skills("Python, Docker and React")
    assert set(result["canonical_skills"]) >= {
        "python", "docker", "react"
    }


def test_case_insensitive():
    result = extract_skills("PYTHON and DOCKER")
    assert "python" in result["canonical_skills"]
    assert "docker" in result["canonical_skills"]


def test_sorted_skills():
    result = extract_skills("React, Python, Docker")
    assert result["canonical_skills"] == sorted(
        result["canonical_skills"]
    )


def test_aliases_returned():
    result = extract_skills("Python3 and Node.js")
    assert len(result["matched_aliases"]) >= 2


def test_unrelated_text():
    result = extract_skills("I enjoy reading books")
    assert result["canonical_skills"] == []
