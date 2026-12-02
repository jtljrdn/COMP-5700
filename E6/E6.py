import difflib
import json
import urllib.error
import urllib.request

PYPI_URL = "https://pypi.org/pypi/{}/json"

HALLUCINATED = {
    "torch": ["torchx-core", "pytorchlib", "torch-nnutils", "torche", "trochkit"],
    "transformers": ["transformerz", "hf-transformers-lite", "transformers-plus-ai", "transfomers", "pytransformerskit"],
    "scikit-learn": ["scikit-learnz", "sklearn-pro-tools", "scikitlearn-ml", "scikit-lern", "pyscikit-learnkit"],
    "pandas": ["pandasx-core", "pypandaslib", "pandas-dfutils", "pandaz", "pnadaskit"],
    "numpy": ["numpyx-core", "pynumpylib", "numpy-arrutils", "numpie", "nmupykit"],
    "accelerate": ["acceleratex-core", "pyacceleratelib", "accelerate-gpuutils", "acelerate", "acclereatekit"],
}


def read_packages(path):
    with open(path) as f:
        return [line.strip() for line in f if line.strip()]


def check_package(name):
    try:
        with urllib.request.urlopen(PYPI_URL.format(name)) as resp:
            data = json.load(resp)
            return f"{name}: EXISTS (latest version {data['info']['version']})"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return f"{name}: NOT FOUND"
        return f"{name}: ERROR (HTTP {e.code})"


def report_status(names, out_path):
    lines = [check_package(name) for name in names]
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def generate_hallucinations(name):
    return HALLUCINATED[name]


def detect_change(original, candidate):
    changes = []
    matcher = difflib.SequenceMatcher(None, original, candidate)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "insert":
            changes.append(f"inserted '{candidate[j1:j2]}'")
        elif tag == "delete":
            changes.append(f"deleted '{original[i1:i2]}'")
        elif tag == "replace":
            changes.append(f"replaced '{original[i1:i2]}' with '{candidate[j1:j2]}'")
    return changes


def main():
    packages = read_packages("reqs.txt")

    for line in report_status(packages, "original.txt"):
        print(line)

    hallucinated = []
    for pkg in packages:
        for fake in generate_hallucinations(pkg):
            print(f"{pkg} -> {fake}: {', '.join(detect_change(pkg, fake))}")
            hallucinated.append(fake)

    for line in report_status(hallucinated, "hallucinated.txt"):
        print(line)


if __name__ == "__main__":
    main()
