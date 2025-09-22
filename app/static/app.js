const uploadForm = document.getElementById('uploadForm');
const resultBox = document.getElementById('result');
const errorBox = document.getElementById('error');

uploadForm.onsubmit = async function(e) {
    e.preventDefault();
    resultBox.style.display = 'none';
    errorBox.style.display = 'none';
    const fileInput = document.getElementById('fileInput');
    if (!fileInput.files.length) return;
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    try {
        const res = await fetch('/upload', { method: 'POST', body: formData });
        if (res.ok) {
            const data = await res.json();
            // Use your local IP for sharing
            const serverIp = '172.16.22.164'; // Change if needed
            const url = `http://${serverIp}:8000${data.download_url}`;
            resultBox.style.display = 'block';
            resultBox.innerHTML =
              `<b>Share this link:</b><br><input type='text' value='${url}' id='copyLink' style='width:90%' readonly> <button class='copy-btn' onclick='navigator.clipboard.writeText(document.getElementById("copyLink").value)'>Copy</button><br><a href='${url}' target='_blank'>Download Link</a>`;
        } else {
            errorBox.style.display = 'block';
            errorBox.innerText = 'Upload failed. Please try again.';
        }
    } catch (err) {
        errorBox.style.display = 'block';
        errorBox.innerText = 'Network error. Please try again.';
    }
};
