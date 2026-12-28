import {
    SelectInput,
} from "./styles";

function LanguageSelector({
    value,
    onChange,
}) {
    const options = [
        {
            value: "en",
            label: "English (US)",
        },
        {
            value: "ja",
            label: "Japanese (日本語)",
        },
        {
            value: "es",
            label: "Spanish (Español)",
        },
        {
            value: "fr",
            label: "French (Français)",
        },
        {
            value: "de",
            label: "German (Deutsch)",
        },
    ];

    return (
        <SelectInput
            id="language"
            value={value}
            onChange={(event) =>
                onChange(event.target.value)
            }
            options={options}
        />
    );
}

export default LanguageSelector;