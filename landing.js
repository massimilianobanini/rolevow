(() => {
  "use strict";
  const REPO="https://github.com/massimilianobanini/rolevow", CHATGPT="https://chatgpt.com/", START_PROMPT=REPO+"\n\nLet's begin.";
  const modal=document.getElementById("prompt-modal"), generatedPrompt=document.getElementById("generated-prompt"), copyStatus=document.getElementById("copy-status"), closeButton=document.getElementById("modal-close"), launchButton=document.getElementById("copy-and-open");
  if(!modal||!generatedPrompt||!copyStatus||!closeButton||!launchButton)return;
  let returnFocus=null, pendingLaunch=null;
  function closeTab(tab){try{if(tab&&!tab.closed)tab.close();}catch(_){}}
  function cancelLaunch(){if(!pendingLaunch)return;const attempt=pendingLaunch;attempt.cancelled=true;closeTab(attempt.tab);pendingLaunch=null;launchButton.disabled=false;}
  function openPrompt(){returnFocus=document.activeElement;generatedPrompt.value=START_PROMPT;copyStatus.textContent="Press Copy and open ChatGPT. Then paste the copied message and send it in ChatGPT.";modal.hidden=false;document.body.style.overflow="hidden";closeButton.focus();}
  function closePrompt(){if(modal.hidden)return;cancelLaunch();modal.hidden=true;document.body.style.overflow="";if(returnFocus&&typeof returnFocus.focus==="function")returnFocus.focus();}
  async function copyPrompt(attempt){const value=generatedPrompt.value;
    // Restricted browsers can throw while accessing the clipboard API itself,
    // not only when writeText rejects. Always fall back or report failure.
    let timer;
    try{if(navigator.clipboard&&typeof navigator.clipboard.writeText==="function"){
      // A stalled permission/API request must not lock the dialog or leave a blank tab.
      const copied=await Promise.race([Promise.resolve(navigator.clipboard.writeText(value)).then(()=>true,()=>false),new Promise(resolve=>{timer=setTimeout(()=>resolve(false),1500);})]);
      if(copied&&!attempt.cancelled)return true;
    }}catch(_){}finally{clearTimeout(timer);}
    if(attempt.cancelled)return false;try{generatedPrompt.focus();generatedPrompt.select();if(document.execCommand("copy"))return true;}catch(_){}return false;}
  document.querySelectorAll("[data-start-rolevow]").forEach(button=>button.addEventListener("click",openPrompt));
  closeButton.addEventListener("click",closePrompt);
  modal.addEventListener("click",event=>{if(event.target===modal)closePrompt();});
  document.addEventListener("keydown",event=>{if(modal.hidden)return;if(event.key==="Escape"){event.preventDefault();closePrompt();return;}if(event.key!=="Tab")return;const focusable=Array.from(modal.querySelectorAll("button, a[href], textarea")).filter(element=>!element.disabled&&element.getClientRects().length);if(!focusable.length)return;const first=focusable[0],last=focusable[focusable.length-1];if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}});
  launchButton.addEventListener("click",async()=>{if(pendingLaunch)return;const attempt={cancelled:false,tab:null};pendingLaunch=attempt;launchButton.disabled=true;
    const copyAttempt=copyPrompt(attempt);try{attempt.tab=window.open("about:blank","_blank");if(attempt.tab)attempt.tab.opener=null;}catch(_){}
    try{const copied=await copyAttempt;const chatTab=attempt.tab;if(attempt.cancelled||pendingLaunch!==attempt){closeTab(chatTab);return;}
      if(!copied){closeTab(chatTab);copyStatus.textContent="Copying failed. No ChatGPT conversation was opened. Copy the selected message manually, or allow clipboard access and try again.";return;}
      if(!chatTab||chatTab.closed){copyStatus.textContent="Message copied, but the browser blocked the new tab. Allow pop-ups and retry, or open chatgpt.com manually. This page is still available.";return;}
      try{chatTab.location.replace(CHATGPT);copyStatus.textContent="Message copied. ChatGPT opened in a new tab: paste the message and press Send.";}catch(_){closeTab(chatTab);copyStatus.textContent="Message copied, but ChatGPT could not open. Open chatgpt.com manually and paste it.";}
    }finally{if(pendingLaunch===attempt){pendingLaunch=null;launchButton.disabled=false;}}
  });
})();
