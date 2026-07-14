import Link from "next/link";

import { PageHeader } from "@/components/layout/page-header";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Privacy Policy",
  description:
    "How Purplehornbill Global Private Limited collects, uses, shares, and protects personal information on purplehornbill.com.",
  path: "/privacy/",
});

function Section({
  id,
  title,
  children,
}: {
  id: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="scroll-mt-28">
      <h2 className="font-heading text-2xl font-bold text-foreground">{title}</h2>
      <div className="mt-4 space-y-4 text-base leading-relaxed text-muted-foreground">{children}</div>
    </section>
  );
}

function Subsection({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h3 className="text-lg font-semibold text-foreground">{title}</h3>
      <div className="mt-3 space-y-3">{children}</div>
    </div>
  );
}

export default function PrivacyPage() {
  return (
    <>
      <PageHeader
        badge="Legal"
        title="Privacy Policy"
        description="Effective Date: May 21, 2026 · Last Updated: May 21, 2026"
      />
      <section className="section-py">
        <div className="container-site max-w-4xl space-y-12">
          <p className="text-lg leading-relaxed text-muted-foreground">
            This Privacy Policy describes how Purplehornbill Global Private Limited (&quot;Company,&quot;
            &quot;we,&quot; &quot;us,&quot; or &quot;our&quot;) collects, uses, shares, and protects personal
            information obtained through our website located at{" "}
            <Link href="/" className="text-primary hover:underline">
              purplehornbill.com
            </Link>{" "}
            (the &quot;Site&quot;). By accessing or using the Site, you agree to the terms of this Privacy Policy.
            This Policy applies to all visitors, users, and others who access the Site.
          </p>

          <Section id="information-we-collect" title="1. Information We Collect">
            <p>
              When you voluntarily submit a form, contact us, or otherwise interact with our Site, we may collect
              the following categories of personal information:
            </p>
            <Subsection title="1.1 Information You Provide Directly">
              <ul className="list-disc space-y-2 pl-6">
                <li>First Name and Last Name</li>
                <li>Email Address</li>
                <li>Company / Organization Name</li>
                <li>Job Title / Role</li>
                <li>Custom Messages or Inquiries you submit through contact forms or other input fields</li>
              </ul>
              <p>
                We collect this information only when you voluntarily provide it to us, such as when completing a
                contact form, requesting a demo, subscribing to updates, or otherwise initiating communication with
                us.
              </p>
            </Subsection>
            <Subsection title="1.2 Information Collected Automatically">
              <p>When you visit the Site, we or our service providers may automatically collect certain technical data, including:</p>
              <ul className="list-disc space-y-2 pl-6">
                <li>IP address and approximate geographic location</li>
                <li>Browser type and version</li>
                <li>Operating system</li>
                <li>Referring URLs and pages visited</li>
                <li>Date and time of access</li>
                <li>Cookie identifiers and similar tracking technologies</li>
              </ul>
              <p>
                This data is collected using cookies, web beacons, log files, and similar technologies. Please refer
                to Section 7 (Cookies and Tracking Technologies) for more details.
              </p>
            </Subsection>
          </Section>

          <Section id="how-we-use" title="2. How We Use Your Information">
            <p>We use the personal information we collect for the following purposes:</p>
            <ul className="list-disc space-y-2 pl-6">
              <li>To respond to your inquiries, messages, and requests</li>
              <li>To provide, maintain, and improve our products and services</li>
              <li>To send you communications you have requested or consented to</li>
              <li>To send administrative information, such as updates to our terms or policies</li>
              <li>To analyze usage patterns and improve Site performance</li>
              <li>To prevent fraud, abuse, and security incidents</li>
              <li>To comply with applicable legal obligations</li>
              <li>To exercise or defend legal claims</li>
            </ul>
            <p>
              We will not use your personal information for purposes that are materially different from those described
              in this Policy without first seeking your consent.
            </p>
          </Section>

          <Section id="gdpr" title="3. Legal Bases for Processing (GDPR — EU/UK Visitors)">
            <p>
              If you are located in the European Economic Area (EEA) or the United Kingdom, we process your personal
              data under the following legal bases pursuant to Regulation (EU) 2016/679 (the General Data Protection
              Regulation, &quot;GDPR&quot;):
            </p>
            <ul className="list-disc space-y-2 pl-6">
              <li>
                <strong className="text-foreground">Consent (Art. 6(1)(a)):</strong> Where you have given clear,
                affirmative consent to the processing of your personal data for specific purposes (e.g., marketing
                communications).
              </li>
              <li>
                <strong className="text-foreground">Contract (Art. 6(1)(b)):</strong> Where processing is necessary to
                perform a contract with you or to take steps at your request prior to entering into a contract.
              </li>
              <li>
                <strong className="text-foreground">Legal Obligation (Art. 6(1)(c)):</strong> Where processing is
                necessary for compliance with a legal obligation to which we are subject.
              </li>
              <li>
                <strong className="text-foreground">Legitimate Interests (Art. 6(1)(f)):</strong> Where processing is
                necessary for the purposes of our legitimate interests or those of a third party, provided that such
                interests are not overridden by your rights and interests (e.g., improving our services, fraud
                prevention, and security).
              </li>
            </ul>
            <Subsection title="3.1 Your GDPR Rights">
              <p>If you are located in the EEA or UK, you have the following rights under the GDPR, subject to applicable exceptions:</p>
              <ul className="list-disc space-y-2 pl-6">
                <li>Right of Access — to obtain a copy of the personal data we hold about you</li>
                <li>Right to Rectification — to request correction of inaccurate or incomplete data</li>
                <li>Right to Erasure (&apos;Right to be Forgotten&apos;) — to request deletion of your personal data under certain conditions</li>
                <li>Right to Restriction of Processing — to request that we restrict the processing of your data</li>
                <li>Right to Data Portability — to receive your data in a structured, commonly used, machine-readable format</li>
                <li>Right to Object — to object to processing based on legitimate interests or for direct marketing purposes</li>
                <li>Right to Withdraw Consent — at any time, where processing is based on consent, without affecting the lawfulness of prior processing</li>
                <li>Right to Lodge a Complaint — with your local data protection supervisory authority</li>
              </ul>
              <p>
                To exercise any of these rights, please contact us using the information in Section 12. We will respond
                within 30 days. We may require verification of your identity prior to fulfilling your request.
              </p>
            </Subsection>
          </Section>

          <Section id="ccpa" title="4. California Privacy Rights (CCPA + CPRA)">
            <p>
              This section applies to residents of the State of California and supplements the information in this
              Privacy Policy. It is provided pursuant to the California Consumer Privacy Act of 2018 (&quot;CCPA&quot;)
              as amended by the California Privacy Rights Act of 2020 (&quot;CPRA&quot;).
            </p>
            <Subsection title="4.1 Categories of Personal Information Collected">
              <p>
                In the past 12 months, we have collected the following categories of personal information from California
                consumers, as defined under Cal. Civ. Code § 1798.140:
              </p>
              <ul className="list-disc space-y-2 pl-6">
                <li><strong className="text-foreground">Identifiers:</strong> Real name, email address</li>
                <li><strong className="text-foreground">Professional or Employment-Related Information:</strong> Company name, job title/role</li>
                <li><strong className="text-foreground">Inferences:</strong> We may draw inferences from your submitted information to understand your interests or service needs</li>
                <li><strong className="text-foreground">Internet or Other Electronic Network Activity:</strong> Browsing history, interaction data, IP address</li>
              </ul>
              <p>
                We do not collect Sensitive Personal Information as defined under CPRA § 1798.121 through our Site forms.
              </p>
            </Subsection>
            <Subsection title="4.2 Sources of Personal Information">
              <p>
                We collect personal information directly from you (via forms and communications), automatically from your
                browser and device, and from third-party analytics and advertising partners.
              </p>
            </Subsection>
            <Subsection title="4.3 Purposes for Collection">
              <p>
                Personal information is collected for the business purposes described in Section 2. We do not sell personal
                information and do not use it for cross-context behavioral advertising without consent.
              </p>
            </Subsection>
            <Subsection title="4.4 Your California Rights">
              <p>As a California resident, you have the following rights under the CCPA/CPRA:</p>
              <ul className="list-disc space-y-2 pl-6">
                <li>Right to Know — request disclosure of the categories and specific pieces of personal information we have collected about you</li>
                <li>Right to Delete — request deletion of personal information we have collected, subject to certain exceptions</li>
                <li>Right to Correct — request correction of inaccurate personal information</li>
                <li>Right to Opt-Out of Sale or Sharing — we do not sell personal information; however, you may submit an opt-out request for any sharing for cross-context behavioral advertising purposes</li>
                <li>Right to Limit Use of Sensitive Personal Information — to the extent we collect sensitive personal information, you may direct us to limit its use</li>
                <li>Right to Non-Discrimination — we will not discriminate against you for exercising any of your CCPA/CPRA rights</li>
              </ul>
              <p>
                To submit a request, please contact us at{" "}
                <a href="mailto:privacy@purplehornbill.com" className="text-primary hover:underline">
                  privacy@purplehornbill.com
                </a>
                . We will respond within 45 days, with an option to extend by an additional 45 days with notice. We will
                verify your identity before processing requests.
              </p>
            </Subsection>
            <Subsection title="4.5 Authorized Agents">
              <p>
                California residents may designate an authorized agent to make requests on their behalf. To do so, the
                agent must provide written authorization signed by the consumer, and we may require additional verification
                of the consumer&apos;s identity.
              </p>
            </Subsection>
            <Subsection title="4.6 Financial Incentives">
              <p>
                We do not offer financial incentives in exchange for the retention, sale, or sharing of personal
                information.
              </p>
            </Subsection>
          </Section>

          <Section id="caloppa" title="5. California Online Privacy Protection Act (CalOPPA)">
            <p>We comply with the California Online Privacy Protection Act (Cal. Bus. &amp; Prof. Code § 22575 et seq.). Accordingly:</p>
            <ul className="list-disc space-y-2 pl-6">
              <li>Users may visit the Site anonymously where technically feasible</li>
              <li>This Privacy Policy is posted prominently and linked from our homepage</li>
              <li>This Privacy Policy discloses the categories of personal information collected and the purposes for collection</li>
              <li>We honor Do Not Track (DNT) signals to the extent required by law. Note that some third-party services integrated into the Site may not respond to DNT signals</li>
              <li>Third parties may collect personally identifiable information about your online activities over time and across different websites when you visit this Site. We do not control such third-party tracking</li>
              <li>If we make material changes to this Privacy Policy, we will update the Effective Date and, where appropriate, notify users by email or prominent notice on the Site</li>
            </ul>
          </Section>

          <Section id="coppa" title="6. Children's Privacy (COPPA)">
            <p>
              Our Site is not directed to, and we do not knowingly collect personal information from, children under the
              age of 13. We comply with the Children&apos;s Online Privacy Protection Act (15 U.S.C. § 6501 et seq.,
              &quot;COPPA&quot;).
            </p>
            <p>
              If you are under 13 years of age, please do not use or access the Site or submit any personal information
              through the Site. If we learn that we have inadvertently collected personal information from a child under
              13 without verifiable parental consent, we will take steps to delete that information as soon as possible.
            </p>
            <p>
              If you are a parent or guardian and believe that your child has provided us with personal information
              without your consent, please contact us immediately at{" "}
              <a href="mailto:privacy@purplehornbill.com" className="text-primary hover:underline">
                privacy@purplehornbill.com
              </a>
              . We will investigate and promptly delete any such information from our records.
            </p>
          </Section>

          <Section id="cookies" title="7. Cookies and Tracking Technologies">
            <p>
              We use cookies and similar tracking technologies (such as web beacons and pixel tags) to enhance your
              experience on the Site, analyze usage, and for other purposes described in this Policy.
            </p>
            <Subsection title="7.1 Types of Cookies We Use">
              <ul className="list-disc space-y-2 pl-6">
                <li><strong className="text-foreground">Strictly Necessary Cookies:</strong> Essential to operate the Site and cannot be switched off in our systems</li>
                <li><strong className="text-foreground">Performance / Analytics Cookies:</strong> Used to understand how visitors interact with the Site (e.g., Google Analytics)</li>
                <li><strong className="text-foreground">Functional Cookies:</strong> Enable enhanced functionality and personalization</li>
                <li><strong className="text-foreground">Targeting / Advertising Cookies:</strong> May be set by our advertising partners to build a profile of your interests</li>
              </ul>
            </Subsection>
            <Subsection title="7.2 Cookie Choices">
              <p>
                You can set your browser to refuse all or some browser cookies, or to alert you when websites set or access
                cookies. If you disable or refuse cookies, please note that some parts of the Site may become inaccessible
                or not function properly. You may also opt out of analytics tracking.
              </p>
            </Subsection>
          </Section>

          <Section id="sharing" title="8. How We Share Your Information">
            <p>We do not sell, rent, or trade your personal information. We may share your information in the following limited circumstances:</p>
            <ul className="list-disc space-y-2 pl-6">
              <li><strong className="text-foreground">Service Providers:</strong> With trusted third-party vendors who assist in operating the Site, conducting business, and providing services, subject to confidentiality obligations.</li>
              <li><strong className="text-foreground">Business Transfers:</strong> In connection with any merger, acquisition, sale of assets, or financing, we may transfer personal information as part of that transaction, subject to appropriate confidentiality protections.</li>
              <li><strong className="text-foreground">Legal Requirements:</strong> Where required by law, regulation, legal process, or governmental request; or to protect the rights, property, or safety of our company, users, or others.</li>
              <li><strong className="text-foreground">With Your Consent:</strong> For any other purpose with your explicit consent.</li>
            </ul>
          </Section>

          <Section id="retention" title="9. Data Retention">
            <p>
              We retain personal information for as long as necessary to fulfill the purposes described in this Policy,
              unless a longer retention period is required or permitted by law. When personal information is no longer
              needed, we securely delete or anonymize it in accordance with our internal data retention schedule.
            </p>
            <p>Specifically:</p>
            <ul className="list-disc space-y-2 pl-6">
              <li>Form submissions are retained for 6 months or until you request deletion</li>
              <li>Log and analytics data are retained for 6 months and then aggregated or deleted</li>
            </ul>
          </Section>

          <Section id="security" title="10. Data Security">
            <p>
              We implement reasonable and appropriate technical and organizational measures designed to protect your
              personal information from unauthorized access, use, alteration, or disclosure. These measures include
              encryption in transit (TLS/HTTPS), access controls, and regular security assessments.
            </p>
            <p>
              However, no data transmission over the internet or electronic storage system is 100% secure. While we strive
              to use commercially acceptable means to protect your personal information, we cannot guarantee its absolute
              security. In the event of a data breach, we will notify affected individuals and relevant authorities as
              required by applicable law.
            </p>
          </Section>

          <Section id="transfers" title="11. International Data Transfers">
            <p>
              Our Site is operated from India. If you access the Site from outside India, your personal information may be
              transferred to and processed in jurisdictions that may have different data protection laws than those in your
              country of residence.
            </p>
            <p>
              For transfers of personal data from the EEA or UK to countries not recognized as providing an adequate level
              of data protection, we rely on appropriate safeguards, such as Standard Contractual Clauses (SCCs) approved
              by the European Commission, or other legally recognized transfer mechanisms.
            </p>
          </Section>

          <Section id="contact" title="12. Contact Us">
            <p>If you have questions, concerns, or requests related to this Privacy Policy or your personal information, please contact us:</p>
            <div className="rounded-lg border border-border bg-card p-6 text-foreground">
              <p className="font-semibold">Purplehornbill Global Private Limited</p>
              <p className="mt-2">Privacy / Data Protection Office</p>
              <p className="mt-2">
                Email:{" "}
                <a href="mailto:privacy@purplehornbill.com" className="text-primary hover:underline">
                  privacy@purplehornbill.com
                </a>
              </p>
              <p className="mt-2">Mailing Address: 54, Vyankatesh Nagar, Panjab National Bank</p>
              <p className="mt-2">
                Website:{" "}
                <Link href="/contact/" className="text-primary hover:underline">
                  purplehornbill.com/contact
                </Link>
              </p>
            </div>
            <p>
              If you are a California resident and wish to exercise your CCPA/CPRA rights, please write to{" "}
              <a href="mailto:privacy@purplehornbill.com" className="text-primary hover:underline">
                privacy@purplehornbill.com
              </a>{" "}
              with the subject line: &quot;California Privacy Request.&quot;
            </p>
            <p>
              If you are in the EEA or UK and wish to exercise your GDPR rights, or if you are unsatisfied with our
              response, you have the right to lodge a complaint with your local supervisory authority.
            </p>
          </Section>

          <Section id="changes" title="13. Changes to This Privacy Policy">
            <p>
              We may update this Privacy Policy from time to time to reflect changes in our practices, technologies, legal
              requirements, or other factors. When we make material changes, we will update the &quot;Effective Date&quot;
              at the top of this Policy and, where appropriate, provide additional notice (such as a prominent notice on the
              Site or an email notification).
            </p>
            <p>
              We encourage you to review this Privacy Policy periodically to stay informed about how we protect your
              information. Your continued use of the Site after any changes constitutes your acceptance of the updated
              Privacy Policy.
            </p>
          </Section>

          <p className="border-t border-border pt-8 text-sm text-muted-foreground">
            © 2026 Purplehornbill Global Private Limited. All rights reserved. This document is a template and does not
            constitute legal advice. Please consult a qualified attorney before publishing.
          </p>
        </div>
      </section>
    </>
  );
}
