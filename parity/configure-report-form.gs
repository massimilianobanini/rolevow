/** Administrative one-off migration. Not a game runtime module.
 * Use only on the separately copied RoleVow form. Never run on Divertoscopio.
 * Replace the placeholder with the ID from the RoleVow copy's edit URL.
 * Review the resulting form and publish through the Google Forms responder UI.
 */
function configureRoleVowReportForm() {
  const TARGET_ID = 'REPLACE_WITH_ROLEVOW_COPY_ID';
  if (TARGET_ID === 'REPLACE_WITH_ROLEVOW_COPY_ID') throw new Error('Set the ID of the RoleVow copy first.');
  const form = FormApp.openById(TARGET_ID);
  const title = 'RoleVow — Reports and Complaints';
  const fields = [
  [
    "Indirizzo email per rispondere",
    "Email address for correspondence",
    "TEXT",
    true,
    "Enter a valid email address. Your Google Account email address is not collected automatically."
  ],
  [
    "Elemento segnalato",
    "Reported item",
    "PARAGRAPH_TEXT",
    true,
    "URL of the GitHub file, page or commit, or a sufficiently precise description."
  ],
  [
    "Descrizione e motivo della segnalazione",
    "Description and reason for the report",
    "PARAGRAPH_TEXT",
    true,
    "Explain the specific issue and why you believe it needs to be reviewed."
  ],
  [
    "Fonti o link di riferimento (facoltativo)",
    "Sources or reference links (optional)",
    "PARAGRAPH_TEXT",
    false,
    ""
  ],
  [
    "Diritto, licenza o condizione eventualmente coinvolta (facoltativo)",
    "Right, licence or term potentially involved (optional)",
    "TEXT",
    false,
    ""
  ],
  [
    "Ulteriori elementi utili (facoltativo)",
    "Additional useful information (optional)",
    "PARAGRAPH_TEXT",
    false,
    "Do not attach personal documents, complete rulebooks or third-party personal data."
  ]
];
  const description = "This form is intended to report issues concerning any RoleVow content, terms or functionality, including copyright, licences, credits, trademarks, privacy and the Negative Price Ultra-Guarantee.\n\nEvery report will be reviewed as soon as possible, and appropriate corrections will be made where necessary.\n\nDo not submit complete rulebooks, payment details, identity documents, sensitive data or unnecessary personal information about third parties.\n\nThis form does not replace the dedicated Negative Price Ultra-Guarantee claim form.\n\nPRIVACY NOTICE\n\nData controller: Massimiliano Banini.\nContact: massimiliano.banini@yahoo.it.\n\nThe information provided will be used to review reports, respond to the sender, improve the project and protect the rights of the parties involved, on the basis of the data controller's legitimate interests and any applicable legal obligations.\n\nThe information will not be used for marketing purposes.\n\nProviding personal data is voluntary. An email address, the reported item and the reason for the report are required to use this form.\n\nResponses will not be published and will only be accessible to the data controller and any authorised persons. Google services are used to collect and manage responses.\n\nData will be retained for as long as necessary to handle the report and, as a rule, for no longer than 24 months after its closure, except where legal obligations or documented needs to protect rights require otherwise.\n\nNo decisions will be based solely on automated processing.\n\nYou may exercise your rights under the GDPR, including access, rectification, erasure, restriction and objection, by contacting the data controller. You may also lodge a complaint with the Italian Data Protection Authority (Garante per la protezione dei dati personali).\n\nRoleVow Privacy Policy:\nhttps://github.com/massimilianobanini/rolevow/blob/main/PRIVACY.md\n\nGoogle Privacy Policy:\nhttps://policies.google.com/privacy?hl=en";
  if (!/^RoleVow\s*[—–-]/i.test(form.getTitle()) && form.getTitle() !== 'Divertoscopio — Segnalazioni e contestazioni') {
    throw new Error('Unexpected form title. No changes made.');
  }
  // Reject the original explicitly by checking the Drive file name of the copy.
  const driveFile = DriveApp.getFileById(TARGET_ID);
  if (!/^RoleVow\s*[—–-]/i.test(driveFile.getName())) {
    throw new Error('The target Drive file is not the RoleVow copy. No changes made.');
  }
  if (form.getResponses().length !== 0) throw new Error('The form already contains responses. Review before changing it.');
  if (form.getDestinationId()) throw new Error('A response destination is linked. Review its privacy and separation before continuing.');
  const items = form.getItems();
  if (items.length !== fields.length) throw new Error('Unexpected question count.');
  for (let i=0; i<items.length; i++) {
    const [it,en,type] = fields[i];
    if (![it,en].includes(items[i].getTitle()) || String(items[i].getType()) !== type) {
      throw new Error('Unexpected question at position '+(i+1)+'. No changes made.');
    }
  }
  // Keep the form closed while editing. Publication is a separate verified step.
  if (form.supportsAdvancedResponderPermissions()) form.setPublished(false);
  else form.setAcceptingResponses(false);
  form.setTitle(title).setDescription(description).setCollectEmail(false)
    .setPublishingSummary(false).setShuffleQuestions(false)
    .setLimitOneResponsePerUser(false).setAllowResponseEdits(false);
  for (let i=0;i<items.length;i++) {
    const [,en,type,required,help] = fields[i];
    const q = type === 'TEXT' ? items[i].asTextItem() : items[i].asParagraphTextItem();
    q.setTitle(en).setHelpText(help).setRequired(required);
    if (i===0) q.setValidation(FormApp.createTextValidation().requireTextIsEmail()
      .setHelpText('Enter a valid email address.').build());
  }
  driveFile.setName(title);
  console.log('English form prepared. Check response destination, notifications, confirmation message and privacy. Publish with general responder access: anyone with the link. Copy the responder link from the UI.');
}
