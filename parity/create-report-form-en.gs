/** Creates a NEW English RoleVow reports form, private response sheet and email alert.
 * Run createRoleVowReportForm once in a new standalone Apps Script project.
 * Does not touch old forms/sheets, the guarantee backend or any GitHub repository.
 * Do not enable native notifications as well unless duplicate notifications are wanted.
 */
const RV_REPORT_TITLE = 'RoleVow — Reports and Complaints';
const RV_REPORT_DESCRIPTION = "This form is intended to report issues concerning any RoleVow content, terms or functionality, including copyright, licences, credits, trademarks, privacy and the Negative Price Ultra-Guarantee.\n\nEvery report will be reviewed as soon as possible, and appropriate corrections will be made where necessary.\n\nDo not submit complete rulebooks, payment details, identity documents, sensitive data or unnecessary personal information about third parties.\n\nThis form does not replace the dedicated Negative Price Ultra-Guarantee claim form.\n\nPRIVACY NOTICE\n\nData controller: Massimiliano Banini.\nContact: massimiliano.banini@yahoo.it.\n\nThe information provided will be used to review reports, respond to the sender, improve the project and protect the rights of the parties involved, on the basis of the data controller's legitimate interests and any applicable legal obligations.\n\nThe information will not be used for marketing purposes.\n\nProviding personal data is voluntary. An email address, the reported item and the reason for the report are required to use this form.\n\nResponses will not be published and will only be accessible to the data controller and any authorised persons. Google services are used to collect and manage responses.\n\nData will be retained for as long as necessary to handle the report and, as a rule, for no longer than 24 months after its closure, except where legal obligations or documented needs to protect rights require otherwise.\n\nNo decisions will be based solely on automated processing.\n\nYou may exercise your rights under the GDPR, including access, rectification, erasure, restriction and objection, by contacting the data controller. You may also lodge a complaint with the Italian Data Protection Authority (Garante per la protezione dei dati personali).\n\nRoleVow Privacy Policy:\nhttps://github.com/massimilianobanini/rolevow/blob/main/PRIVACY.md\n\nGoogle Privacy Policy:\nhttps://policies.google.com/privacy?hl=en";
const RV_REPORT_QUESTIONS = [
  {
    "title": "Email address for correspondence",
    "type": "TEXT",
    "required": true,
    "help": "Enter a valid email address. Your Google Account email address is not collected automatically."
  },
  {
    "title": "Reported item",
    "type": "PARAGRAPH_TEXT",
    "required": true,
    "help": "URL of the GitHub file, page or commit, or a sufficiently precise description."
  },
  {
    "title": "Description and reason for the report",
    "type": "PARAGRAPH_TEXT",
    "required": true,
    "help": "Explain the specific issue and why you believe it needs to be reviewed."
  },
  {
    "title": "Sources or reference links (optional)",
    "type": "PARAGRAPH_TEXT",
    "required": false,
    "help": ""
  },
  {
    "title": "Right, licence or term potentially involved (optional)",
    "type": "TEXT",
    "required": false,
    "help": ""
  },
  {
    "title": "Additional useful information (optional)",
    "type": "PARAGRAPH_TEXT",
    "required": false,
    "help": "Do not attach personal documents, complete rulebooks or third-party personal data."
  }
];
const RV_REPORT_KEYS = {form:'RV_NEW_REPORT_FORM_ID',sheet:'RV_NEW_REPORT_SHEET_ID',email:'RV_NEW_REPORT_NOTIFICATION_EMAIL'};

/** getDestinationId throws for a fresh, unlinked form in Apps Script.
 * Only the known missing-destination error is treated as absence.
 * Permission, network and all unexpected errors remain fatal.
 */
function rvReportDestinationId_(form) {
  try {
    return form.getDestinationId() || null;
  } catch (error) {
    const message = String(error && error.message || error);
    if (/^(?:Exception:\s*)?(?:The form currently has no response destination|Il modulo attualmente non ha una destinazione di risposta)\.?$/i.test(message.trim())) return null;
    throw error;
  }
}

/** Resume only a form whose complete English structure matches this builder.
 * The display title alone is not a reliable identifier after a partial setup.
 */
function rvReportTitleKey_(value) {
  return String(value || '').normalize('NFKC').replace(/[\u2010-\u2015\u2212]/g,'-').replace(/\s+/g,' ').trim();
}
function rvReportCanResume_(title, count, actual, expected, description, expectedDescription, expectedTitle) {
  if (count === 0) return rvReportTitleKey_(title) === rvReportTitleKey_(expectedTitle);
  const normalizeDescription = s => String(s || '').replace(/\r\n/g,'\n').trim();
  return JSON.stringify(actual) === JSON.stringify(expected) &&
         normalizeDescription(description) === normalizeDescription(expectedDescription);
}
function rvReportQuestionSchema_(form) {
  return form.getItems().map(item => {
    const type = String(item.getType());
    const q = type === 'TEXT' ? item.asTextItem() : type === 'PARAGRAPH_TEXT' ? item.asParagraphTextItem() : null;
    return {title:item.getTitle(), type, required:q ? q.isRequired() : null};
  });
}

function createRoleVowReportForm() {
  const lock=LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const p=PropertiesService.getScriptProperties();
    const email=Session.getEffectiveUser().getEmail();
    if (!email || !email.includes('@')) throw new Error('Cannot identify the account for notification delivery. No new files created.');
    p.setProperty(RV_REPORT_KEYS.email,email);
    let form;
    const existing=p.getProperty(RV_REPORT_KEYS.form);
    if (existing) {
      form=FormApp.openById(existing);
      const actual = rvReportQuestionSchema_(form);
      const expected = RV_REPORT_QUESTIONS.map(({title,type,required})=>({title,type,required}));
      if (!rvReportCanResume_(form.getTitle(),actual.length,actual,expected,form.getDescription(),RV_REPORT_DESCRIPTION,RV_REPORT_TITLE)) {
        throw new Error('Stored form does not match the English RoleVow schema. Title: '+JSON.stringify(form.getTitle())+'; questions: '+actual.length+'. No changes made.');
      }
      if (form.getTitle() !== RV_REPORT_TITLE) form.setTitle(RV_REPORT_TITLE);
      console.log('Reusing the previously created RoleVow form; English structure verified.');
    } else {
      form=FormApp.create(RV_REPORT_TITLE,false);
      p.setProperty(RV_REPORT_KEYS.form,form.getId());
    }
    const items=form.getItems();
    if(items.length===0) {
      if(form.supportsAdvancedResponderPermissions()) form.setPublished(false);
      form.setDescription(RV_REPORT_DESCRIPTION)
          .setCollectEmail(false).setPublishingSummary(false)
          .setAllowResponseEdits(false).setLimitOneResponsePerUser(false)
          .setShuffleQuestions(false).setIsQuiz(false)
          .setShowLinkToRespondAgain(false)
          .setConfirmationMessage('Thank you. Your report has been received and will be reviewed as soon as possible.');
      RV_REPORT_QUESTIONS.forEach((q,i)=>{
        const item=q.type==='TEXT'?form.addTextItem():form.addParagraphTextItem();
        item.setTitle(q.title).setRequired(q.required);
        if(q.help)item.setHelpText(q.help);
        if(i===0)item.setValidation(FormApp.createTextValidation().requireTextIsEmail().setHelpText('Enter a valid email address.').build());
      });
    }
    const current=form.getItems().map(item=>{
      const type=String(item.getType());
      const q=type==='TEXT'?item.asTextItem():type==='PARAGRAPH_TEXT'?item.asParagraphTextItem():null;
      return {title:item.getTitle(),type,required:q?q.isRequired():null};
    });
    const expected=RV_REPORT_QUESTIONS.map(({title,type,required})=>({title,type,required}));
    if(!rvReportCanResume_(form.getTitle(),current.length,current,expected,form.getDescription(),RV_REPORT_DESCRIPTION,RV_REPORT_TITLE)||current.length!==expected.length) throw new Error('Form is incomplete or modified. Review it before publishing; do not create another copy.');
    let sheetId=p.getProperty(RV_REPORT_KEYS.sheet);
    if(!sheetId){
      if(rvReportDestinationId_(form))throw new Error('Unexpected existing response destination.');
      const sheet=SpreadsheetApp.create(RV_REPORT_TITLE+' — Responses');
      sheetId=sheet.getId();
      p.setProperty(RV_REPORT_KEYS.sheet,sheetId);
    }
    // Both Sheets setters return void; do not chain them. Also finish a sheet
    // whose ID was saved before an earlier run stopped.
    const responseSheet=SpreadsheetApp.openById(sheetId);
    if(responseSheet.getName()!==RV_REPORT_TITLE+' — Responses')throw new Error('Unexpected stored response spreadsheet title.');
    if(DriveApp.getFileById(sheetId).getSharingAccess()!==DriveApp.Access.PRIVATE)throw new Error('Response spreadsheet is not private. Stop.');
    responseSheet.setSpreadsheetLocale('en_US');
    responseSheet.setSpreadsheetTimeZone('Europe/Rome');
    const dest=rvReportDestinationId_(form);
    if(dest&&dest!==sheetId)throw new Error('Unexpected response destination.');
    if(!dest)form.setDestination(FormApp.DestinationType.SPREADSHEET,sheetId);
    if(form.getDestinationId()!==sheetId)throw new Error('Destination verification failed.');
    // One installed trigger for this form only.
    const handler='notifyRoleVowReportSubmission';
    const own=ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()===handler&&t.getTriggerSourceId()===form.getId());
    if(!own.length)ScriptApp.newTrigger(handler).forForm(form).onFormSubmit().create();
    if(own.length>1)throw new Error('Duplicate notification triggers; review before publishing.');
    if(form.supportsAdvancedResponderPermissions())form.setPublished(true);
    form.setAcceptingResponses(true);
    // Published-view reader permission is not an editor permission.
    // Prefer the Drive advanced service if enabled; otherwise use the official REST endpoint.
    // If access cannot be configured automatically, use Forms > Published > Manage > Anyone with the link.
    let publicResponder=false;
    try {
      const base='https://www.googleapis.com/drive/v3/files/'+encodeURIComponent(form.getId())+'/permissions';
      const headers={Authorization:'Bearer '+ScriptApp.getOAuthToken()};
      const listUrl=base+'?includePermissionsForView=published&fields=permissions(id,type,role,view)';
      function list(){
        const response=UrlFetchApp.fetch(listUrl,{headers,muteHttpExceptions:true});
        if(response.getResponseCode()!==200)throw new Error('Published permissions read failed: HTTP '+response.getResponseCode());
        return JSON.parse(response.getContentText()).permissions||[];
      }
      const isPublic=x=>x.type==='anyone'&&x.role==='reader'&&x.view==='published';
      if(!list().some(isPublic)){
        const response=UrlFetchApp.fetch(base,{method:'post',contentType:'application/json',headers,payload:JSON.stringify({type:'anyone',role:'reader',view:'published',allowFileDiscovery:false}),muteHttpExceptions:true});
        if(response.getResponseCode()<200||response.getResponseCode()>=300)throw new Error('Published permission creation failed: HTTP '+response.getResponseCode());
      }
      publicResponder=list().some(isPublic);
    } catch(error) {
      console.log('Set responder access manually in Google Forms (Published > Manage > Anyone with the link). '+error.message);
    }
    console.log(JSON.stringify({formEditUrl:form.getEditUrl(),respondentUrl:form.getPublishedUrl(),responseSheetUrl:SpreadsheetApp.openById(sheetId).getUrl(),publicResponderPermissionVerified:publicResponder,acceptsResponses:form.isAcceptingResponses(),notificationTriggerInstalled:true,notificationDelivery:'NOT TESTED — submit a real synthetic response from the public respondent page'},null,2));
  } finally {lock.releaseLock();}
}

function notifyRoleVowReportSubmission(e){
  const p=PropertiesService.getScriptProperties();
  const formId=p.getProperty(RV_REPORT_KEYS.form);
  const sheetId=p.getProperty(RV_REPORT_KEYS.sheet);
  const to=p.getProperty(RV_REPORT_KEYS.email);
  if(!e||!e.source||!e.response||e.source.getId()!==formId||!sheetId||!to)throw new Error('Unrecognised form submission event.');
  // No report text, email addresses, or other claimant data are sent in the alert.
  MailApp.sendEmail({to,subject:'RoleVow — New report or complaint',body:'A new report has been submitted. Review it in your private response spreadsheet:\nhttps://docs.google.com/spreadsheets/d/'+sheetId+'/edit'});
}
