/* The local server owns recovery. No browser storage or cross-origin requests. */
const drafts = [];
for (const form of document.querySelectorAll("form[data-draft]")) {
    const controls = form.querySelector("[data-draft-controls]");
    const status = controls.querySelector('[role="status"]');
    const revision = form.elements.draft_revision;
    const answer = form.elements.answer ?? form.elements.question;
    const number = form.elements.number ?? form.elements.pointer;
    const read = () => [answer.value, number?.value ?? ""];
    let saved = read();
    let pending;
    let timer;
    let submit = false;
    controls.hidden = false;

    async function save() {
        clearTimeout(timer);
        while (pending) {
            if (!await pending) return false;
        }
        const values = read();
        if (values[0] === saved[0] && values[1] === saved[1]) return true;
        const data = new URLSearchParams();
        for (const name of ["version", "stage", "turn", "session", "occurrence", "draft_focus", "draft_tutor", "draft_revision"]) {
            if (form.elements[name]) data.set(name, form.elements[name].value);
        }
        data.set("answer", values[0]);
        data.set("number", values[1]);
        status.textContent = "Saving draft…";
        pending = (async () => {
            try {
                const response = await fetch(form.dataset.draft, {
                    method: "POST", body: data, keepalive: true, cache: "no-store",
                });
                if (!response.ok) {
                    status.textContent = response.status === 409
                        ? "Draft could not be saved. Copy your text before reopening the question."
                        : "Draft could not be saved. Try again.";
                    return false;
                }
                revision.value = (await response.json()).revision;
                saved = values;
                status.textContent = values.some(Boolean) ? "Draft saved." : "Draft discarded.";
                return true;
            } catch {
                status.textContent = "Draft could not be saved. Try again or copy your text.";
                return false;
            } finally {
                pending = undefined;
            }
        })();
        return pending;
    }

    form.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(save, 180);
    });
    form.addEventListener("submit", async (event) => {
        if (submit) return;
        event.preventDefault();
        if (await save()) {
            submit = true;
            form.requestSubmit(event.submitter);
        }
    });
    controls.querySelector("[data-discard]").addEventListener("click", async () => {
        if (pending && !await pending) return;
        const previous = read();
        answer.value = "";
        if (number) number.value = "";
        if (!await save()) {
            answer.value = previous[0];
            if (number) number.value = previous[1];
        }
    });
    drafts.push({save, dirty: () => pending || !read().every((value, i) => value === saved[i])});
}
document.addEventListener("click", async (event) => {
    const anchor = event.target.closest("a[href]");
    if (!anchor || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey
        || event.altKey || anchor.target || anchor.hash && anchor.pathname === location.pathname
        || anchor.origin !== location.origin) return;
    if (!drafts.some(draft => draft.dirty())) return;
    event.preventDefault();
    if ((await Promise.all(drafts.map(draft => draft.save()))).every(Boolean)) location.assign(anchor.href);
});
document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") drafts.forEach(draft => { void draft.save(); });
});
window.addEventListener("pagehide", () => { drafts.forEach(draft => { void draft.save(); }); });
window.addEventListener("pageshow", (event) => {
    if (event.persisted && drafts.length) location.reload();
});


const followUp = document.getElementById("answer-tutor-check");
if (followUp) {
    const question = document.getElementById("tutor-question");
    const pointer = document.getElementById("tutor-field");
    const check = document.getElementById("tutor-check-question").textContent;
    followUp.hidden = false;
    const protectDraft = () => { followUp.disabled = question.value.length > 0; };
    question.addEventListener("input", protectDraft);
    protectDraft();
    followUp.addEventListener("click", () => {
        if (question.value.length) return;
        pointer.value = followUp.dataset.field;
        question.value = "Your check: " + check + "\nMy reasoning: ";
        question.dispatchEvent(new Event("input", {bubbles: true}));
        question.focus();
        question.setSelectionRange(question.value.length, question.value.length);
    });
}

const copyMessage = document.getElementById("copy-chat-message");
if (copyMessage && navigator.clipboard) {
    copyMessage.hidden = false;
    copyMessage.addEventListener("click", async () => {
        const message = document.getElementById("chat-message");
        const status = document.getElementById("copy-status");
        try {
            await navigator.clipboard.writeText(message.value);
            status.textContent = "Copied.";
        } catch {
            message.select();
            status.textContent = "Message selected. Use your device’s copy command.";
        }
    });
}

// Check file metadata while the page is visible. Revalidate the evidence only after a change.
const studyPage = document.querySelector("main[data-checkpoint]");
if (studyPage?.dataset.checkpoint) {
    const connection = document.getElementById("live-connection");
    const latest = document.getElementById("research-update");
    const findings = document.getElementById("checked-findings");
    let version = studyPage.dataset.checkpoint;
    let timer;
    let checking = false;
    let delay = 5000;

    function schedule() {
        clearTimeout(timer);
        if (!document.hidden && !checking) timer = setTimeout(check, delay);
    }

    async function check() {
        if (document.hidden || checking) return;
        checking = true;
        try {
            const hint = await fetch("checkpoint", {cache: "no-store"});
            if (!hint.ok) throw Error();
            const next = await hint.text();
            if (next !== version && findings) {
                const response = await fetch("./", {cache: "no-store"});
                if (!response.ok) throw Error();
                const page = new DOMParser().parseFromString(await response.text(), "text/html");
                const replacement = page.getElementById("checked-findings");
                if (!replacement) throw Error();
                if (replacement.innerHTML !== findings.innerHTML) {
                    const expanded = findings.querySelector("details[open]");
                    const focusedLink = findings.contains(document.activeElement) && document.activeElement.closest("a");
                    if (expanded && replacement.querySelector("details")) replacement.querySelector("details").open = true;
                    findings.replaceChildren(...replacement.childNodes);
                    if (focusedLink) {
                        const current = [...findings.querySelectorAll("a")].find(a => a.href === focusedLink.href && a.textContent === focusedLink.textContent);
                        current?.focus({preventScroll: true});
                    }
                }
                version = page.querySelector("main").dataset.checkpoint;
            } else if (next !== version && latest) {
                latest.hidden = false;
                version = next;
            }
            connection.hidden = true;
            delay = findings ? 5000 : 15000;
        } catch {
            connection.hidden = false;
            delay = Math.min(delay * 2, 60000);
        } finally {
            checking = false;
            schedule();
        }
    }

    document.addEventListener("visibilitychange", () => {
        clearTimeout(timer);
        if (!document.hidden) void check();
    });
    schedule();
}
