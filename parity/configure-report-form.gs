/** Administrative one-off migration. Not a game runtime module.
 * Use only on the separately copied RoleVow form. Never run on Divertoscopio.
 * Replace the placeholder with the ID from the RoleVow copy's edit URL.
 * Review the resulting form and publish through the Google Forms responder UI.
 */
const RV_REPORT_FORM_ID = 'REPLACE_WITH_ROLEVOW_COPY_ID';
const RV_REPORT_SHEET_ID = 'REPLACE_WITH_ROLEVOW_RESPONSE_SHEET_ID';
function rvReportForm_() {
  if (RV_REPORT_FORM_ID.startsWith('REPLACE_') || RV_REPORT_SHEET_ID.startsWith('REPLACE_')) throw new Error('Set the two IDs from the separate RoleVow copy and response spreadsheet.');
  const form = FormApp.openById(RV_REPORT_FORM_ID);
  const driveFile = DriveApp.getFileById(RV_REPORT_FORM_ID);
  if (!/^RoleVow\s*[—–-]/i.test(driveFile.getName())) throw new Error('Not the RoleVow copy.');
  if (form.getDestinationId() !== RV_REPORT_SHEET_ID) throw new Error('Unexpected or missing response destination. No changes made.');
  const sheetFile = DriveApp.getFileById(RV_REPORT_SHEET_ID);
  if (!/^RoleVow\s*[—–-]/i.test(sheetFile.getName()) || sheetFile.getSharingAccess() !== DriveApp.Access.PRIVATE) throw new Error('Response spreadsheet does not match the private RoleVow destination.');
  return form;
}
function configureRoleVowReportForm() {
  const form = rvReportForm_();
  const TARGET_ID = RV_REPORT_FORM_ID;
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
  // The existing private response spreadsheet is preserved, never detached or overwritten.
  const items = form.getItems();
  if (items.length !== fields.length) throw new Error('Unexpected question count.');
  for (let i=0; i<items.length; i++) {
    const [it,en,type] = fields[i];
    if (![it,en].includes(items[i].getTitle()) || String(items[i].getType()) !== type) {
      throw new Error('Unexpected question at position '+(i+1)+'. No changes made.');
    }
  }
  // Pause response intake temporarily without changing publishing permissions.
  const wasAccepting = form.isAcceptingResponses();
  if (wasAccepting) form.setAcceptingResponses(false);
  if (form.getResponses().length !== 0) {
    if (wasAccepting) form.setAcceptingResponses(true);
    throw new Error('A response arrived before editing. Review manually.');
  }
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
  if (wasAccepting) form.setAcceptingResponses(true);
  console.log('English form prepared; existing linked sheet and publishing permissions preserved.');
  auditRoleVowReportForm();
}

/** Read-only audit. No response contents, e-mail addresses or payment information are logged. */
function auditRoleVowReportForm() {
  const form = rvReportForm_();
  const expected = [
    ['Email address for correspondence','TEXT',true],
    ['Reported item','PARAGRAPH_TEXT',true],
    ['Description and reason for the report','PARAGRAPH_TEXT',true],
    ['Sources or reference links (optional)','PARAGRAPH_TEXT',false],
    ['Right, licence or term potentially involved (optional)','TEXT',false],
    ['Additional useful information (optional)','PARAGRAPH_TEXT',false]
  ];
  const actual = form.getItems().map(item => {
    const type = String(item.getType());
    const q = type === 'TEXT' ? item.asTextItem() :
      type === 'PARAGRAPH_TEXT' ? item.asParagraphTextItem() : null;
    return [item.getTitle(), type, q ? q.isRequired() : null];
  });
  const result = {
    title:form.getTitle(),
    englishFieldsMatch:JSON.stringify(actual)===JSON.stringify(expected),
    englishPrivacyPresent:form.getDescription().includes('PRIVACY NOTICE') &&
      form.getDescription().includes('massimilianobanini/rolevow/blob/main/PRIVACY.md'),
    acceptsResponses:form.isAcceptingResponses(),
    published:form.supportsAdvancedResponderPermissions()?form.isPublished():null,
    respondentUrl:form.getPublishedUrl(),
    collectsAccountEmail:form.collectsEmail(),
    publishesSummary:form.isPublishingSummary(),
    linkedPrivateSpreadsheet:true,
    responseCount:form.getResponses().length,
    nativeEmailNotification:'VERIFY BY MANUAL RESPONDENT SUBMISSION',
    actualFields:actual
  };
  console.log(JSON.stringify(result,null,2));
}
