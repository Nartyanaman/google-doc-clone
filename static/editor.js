// editor.js - sets up Quill, autosave, socket.io realtime
const socket = io(); // connects to same origin

const quill = new Quill('#editor', { theme: 'snow' });

// If sharing is view-only, disable editing
if (typeof sharedMode !== 'undefined' && sharedMode === 'view') {
  quill.disable();
}

// Join socket room
socket.emit("join", { doc_id: docId });

// When remote delta arrives, apply it
socket.on("remote-delta", function(data){
  if(data.delta) {
    quill.updateContents(data.delta);
  }
});

// On text change, send delta to server then let server broadcast to others
quill.on('text-change', function(delta, oldDelta, source){
  if (source !== 'user') return;
  socket.emit("delta", { doc_id: docId, delta: delta });
});

// Save function
function saveNow() {
  const content = document.querySelector(".ql-editor").innerHTML;
  fetch(`/doc/${docId}/save`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ content })
  }).then(res => res.json()).then(j => {
    console.log("Saved", j);
  });
}

document.getElementById("saveBtn").addEventListener("click", saveNow);

// autosave every 2 seconds
setInterval(saveNow, 2000);

// handle download button (if exists)
const dlBtn = document.getElementById("downloadBtn");
if(dlBtn) {
  dlBtn.addEventListener("click", function(){
    window.location.href = `/doc/${docId}/download`;
  });
}

// leave room on unload
window.addEventListener("beforeunload", function(){
  socket.emit("leave", { doc_id: docId });
});
