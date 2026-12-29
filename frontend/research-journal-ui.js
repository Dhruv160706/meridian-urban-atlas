const atlasResearchWithoutJournalGuide=renderResearch;
renderResearch=async function(target){
  await atlasResearchWithoutJournalGuide(target);
  const hubs=target.querySelector(".research-hubs");
  if(!hubs)return;
  const guide=document.createElement("div");
  guide.id="journal-directory";
  guide.innerHTML=atlasJournalGuideMarkup();
  hubs.before(guide);
};
function refreshJournalGuide(){const host=document.querySelector("#journal-directory");if(host)host.innerHTML=atlasJournalGuideMarkup()}
document.addEventListener("click",event=>{const button=event.target.closest("[data-journal-quartile]");if(!button)return;atlasJournalQuartile=button.dataset.journalQuartile;refreshJournalGuide();document.querySelector('[data-journal-quartile="'+CSS.escape(atlasJournalQuartile)+'"]')?.focus({preventScroll:true})});
document.addEventListener("change",event=>{if(!event.target.matches("[data-journal-theme]"))return;atlasJournalTheme=event.target.value;refreshJournalGuide();document.querySelector("[data-journal-theme]")?.focus({preventScroll:true})});
document.addEventListener("input",event=>{if(!event.target.matches("[data-journal-search]"))return;atlasJournalQuery=event.target.value;const start=event.target.selectionStart,end=event.target.selectionEnd;clearTimeout(window.atlasJournalSearchTimer);window.atlasJournalSearchTimer=setTimeout(()=>{refreshJournalGuide();const input=document.querySelector("[data-journal-search]");if(input){input.focus({preventScroll:true});input.setSelectionRange(start,end)}},140)});
