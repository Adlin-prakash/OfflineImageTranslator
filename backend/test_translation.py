import argostranslate.translate


text = "ようこそ"

translated_text = argostranslate.translate.translate(
    text,
    "ja",
    "en",
)

print("Original:")
print(text)

print("\nTranslated:")
print(translated_text)