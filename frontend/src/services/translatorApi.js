const API_BASE_URL = "http://127.0.0.1:8000";

export async function translateImage(image, targetLanguage) {
    const formData = new FormData();
    formData.append("image", image);
    formData.append("target_language", targetLanguage);

    const response = await fetch(`${API_BASE_URL}/api/translate-image-final`, {
        method: "POST",
        body: formData,
    });

    let data;
    try {
        data = await response.json();
    } catch {
        throw new Error("Server returned an invalid response.");
    }

    if (!response.ok) {
        throw new Error(data.detail || "Image translation failed.");
    }

    return data;
}
