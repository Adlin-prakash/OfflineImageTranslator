import {
    useEffect,
    useState,
} from "react";

import ImageUploader from "../components/ImageUploader";
import LanguageSelector from "../components/LanguageSelector";
import ImagePreview from "../components/ImagePreview";
import Header from "../components/Header";
import Footer from "../components/Footer";

import {
    AppLayout,
    MainContent,
    BaseCard,
    ResultCard,
    PrimaryButton,
    SuccessButton,
    StatCard,
    ErrorBanner,
} from "../components/styles";

import {
    translateImage,
} from "../services/translatorApi";


function FullPage() {
    // ========================================================
    // STATE
    // ========================================================

    const [image, setImage] =
        useState(null);

    const [originalPreview, setOriginalPreview] =
        useState(null);

    const [translatedPreview, setTranslatedPreview] =
        useState(null);

    const [targetLanguage, setTargetLanguage] =
        useState("en");

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState("");

    const [result, setResult] =
        useState(null);


    // ========================================================
    // IMAGE SELECTED
    // ========================================================

    function handleImageSelected(file) {
        setImage(file);

        setError("");

        setResult(null);

        setTranslatedPreview(null);


        if (originalPreview) {
            URL.revokeObjectURL(
                originalPreview
            );
        }


        const previewUrl =
            URL.createObjectURL(file);

        setOriginalPreview(previewUrl);
    }


    // ========================================================
    // TRANSLATE
    // ========================================================

    async function handleTranslate() {
        if (!image) {
            setError(
                "Please upload an image first."
            );

            return;
        }


        setLoading(true);

        setError("");

        setTranslatedPreview(null);


        try {
            const data =
                await translateImage(
                    image,
                    targetLanguage
                );


            setResult(data);


            setTranslatedPreview(
                `http://127.0.0.1:8000${data.image_url}`
            );
        } catch (err) {
            console.error(err);

            setError(
                err.message ||
                "Translation failed."
            );
        } finally {
            setLoading(false);
        }
    }


    // ========================================================
    // DOWNLOAD
    // ========================================================

    function handleDownload() {
        if (!translatedPreview) {
            return;
        }


        const link =
            document.createElement("a");

        link.href =
            translatedPreview;

        link.download =
            "translated-image.png";


        document.body.appendChild(link);

        link.click();

        document.body.removeChild(link);
    }


    // ========================================================
    // CLEANUP
    // ========================================================

    useEffect(() => {
        return () => {
            if (originalPreview) {
                URL.revokeObjectURL(
                    originalPreview
                );
            }
        };
    }, [originalPreview]);


    // ========================================================
    // UI
    // ========================================================

    return (
        <AppLayout>

            {/* HEADER */}
            <Header />


            {/* MAIN */}
            <MainContent>

                {/* CONTROL CARD */}
                <BaseCard>

                    <ImageUploader
                        onImageSelected={
                            handleImageSelected
                        }
                    />


                    <LanguageSelector
                        value={targetLanguage}
                        onChange={
                            setTargetLanguage
                        }
                    />


                    <PrimaryButton
                        onClick={
                            handleTranslate
                        }
                        disabled={
                            loading ||
                            !image
                        }
                    >
                        {loading
                            ? "Translating..."
                            : "Translate Image"}
                    </PrimaryButton>


                    {error && (
                        <ErrorBanner
                            message={error}
                        />
                    )}

                </BaseCard>


                {/* PREVIEWS */}
                <section
                    className="
                        mt-8
                        grid
                        grid-cols-1
                        gap-6
                        min-[801px]:grid-cols-2
                    "
                >
                    <ImagePreview
                        title="Original Image"
                        src={originalPreview}
                    />

                    <ImagePreview
                        title="Translated Image"
                        src={translatedPreview}
                    />
                </section>


                {/* DOWNLOAD */}
                {translatedPreview && (
                    <section
                        className="
                            mt-8
                            flex
                            justify-center
                        "
                    >
                        <SuccessButton
                            onClick={
                                handleDownload
                            }
                        >
                            Download Translated Image
                        </SuccessButton>
                    </section>
                )}


                {/* RESULT */}
                {result && (
                    <ResultCard
                        title="Translation Details"
                    >
                        <div
                            className="
                                flex
                                flex-col
                                gap-4
                                min-[801px]:flex-row
                                min-[801px]:gap-8
                            "
                        >
                            <StatCard
                                label="Detected Text"
                                value={
                                    result.detected_text_count
                                }
                            />

                            <StatCard
                                label="Translation Groups"
                                value={
                                    result.translation_group_count
                                }
                            />
                        </div>
                    </ResultCard>
                )}

            </MainContent>


            {/* FOOTER */}
            <Footer />

        </AppLayout>
    );
}

export default FullPage;