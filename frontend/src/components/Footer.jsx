import { FooterLayout } from "./styles";

function Footer() {
    return (
        <FooterLayout>
            <span className="mr-2 inline-flex items-center gap-1 font-semibold text-[var(--text-primary)]">
                🔒 Local Processing
            </span>

            <span>
                Your images are processed entirely on your
                machine and never sent to cloud servers.
            </span>
        </FooterLayout>
    );
}

export default Footer;