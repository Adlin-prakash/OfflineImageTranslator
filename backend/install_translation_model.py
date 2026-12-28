import argostranslate.package


print("Updating Argos package index...")

argostranslate.package.update_package_index()

print("Searching for Japanese -> English package...")

available_packages = (
    argostranslate.package.get_available_packages()
)

package = next(
    (
        p
        for p in available_packages
        if p.from_code == "ja"
        and p.to_code == "en"
    ),
    None,
)

if package is None:
    raise RuntimeError(
        "Japanese -> English translation package not found."
    )

print("Package found:")
print(f"From: {package.from_name}")
print(f"To:   {package.to_name}")

print("Downloading package...")

download_path = package.download()

print(f"Downloaded to: {download_path}")

print("Installing package...")

argostranslate.package.install_from_path(
    download_path
)

print("Japanese -> English installed successfully!")