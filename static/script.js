const uploadForm = document.getElementById("uploadForm");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const analysisSection = document.getElementById("analysisSection");
const resultsSection = document.getElementById("resultsSection");

const summaryRole = document.getElementById("summaryRole");
const summaryReadiness = document.getElementById("summaryReadiness");
const summarySkills = document.getElementById("summarySkills");
const summaryWords = document.getElementById("summaryWords");

const skillsBox = document.getElementById("skillsBox");
const rolesBox = document.getElementById("rolesBox");
const gapBox = document.getElementById("gapBox");
const roadmapBox = document.getElementById("roadmapBox");
const skillResourcesBox = document.getElementById("skillResourcesBox");
const roleResourcesBox = document.getElementById("roleResourcesBox");
const companiesBox = document.getElementById("companiesBox");
const jobsBox = document.getElementById("jobsBox");
const rawTextBox = document.getElementById("rawTextBox");
const sectionsBox = document.getElementById("sectionsBox");

const selectedRoleDropdown = document.getElementById("selectedRoleDropdown");
const timelineMonths = document.getElementById("timeline_months");
const preferredLevel = document.getElementById("preferred_level");
const generatePlanBtn = document.getElementById("generatePlanBtn");
const planStatus = document.getElementById("planStatus");

let currentData = {
    rawText: "",
    allSkills: [],
    roleMatches: [],
    wordCount: 0,
    sections: {}
};

uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const formData = new FormData();
    const fileInput = document.getElementById("resume");

    if (!fileInput.files.length) {
        setStatus(uploadStatus, "Please choose a resume file first.", "error");
        return;
    }

    formData.append("resume", fileInput.files[0]);

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Analyzing...";
    setStatus(uploadStatus, "Extracting skills and matching roles...", "info", true);

    try {
        const response = await fetch("/analyze-initial", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!data.success) {
            setStatus(uploadStatus, `Error: ${data.error}`, "error");
            uploadBtn.disabled = false;
            uploadBtn.textContent = "Upload & Analyze";
            return;
        }

        currentData.rawText = data.raw_text || "";
        currentData.allSkills = data.skills?.all_skills || [];
        currentData.roleMatches = data.role_matches || [];
        currentData.wordCount = data.resume_summary?.word_count || 0;
        currentData.sections = data.resume_summary?.sections || {};

        renderSummaryAfterUpload(data);
        renderSkills(data.skills);
        renderRoles(data.role_matches);
        renderResumeDetails(data);

        fillRoleDropdown(data.role_matches);

        analysisSection.classList.remove("hidden");
        resultsSection.classList.add("hidden");

        setStatus(uploadStatus, "Resume analyzed successfully. Now choose your target role and generate a plan.", "success");
        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload & Analyze";

    } catch (error) {
        setStatus(uploadStatus, `Request failed: ${error}`, "error");
        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload & Analyze";
    }
});

generatePlanBtn.addEventListener("click", async () => {
    if (!selectedRoleDropdown.value) {
        setStatus(planStatus, "Please choose a target role first.", "error");
        return;
    }

    const formData = new FormData();
    formData.append("all_skills_json", JSON.stringify(currentData.allSkills));
    formData.append("raw_text", currentData.rawText);
    formData.append("selected_role", selectedRoleDropdown.value);
    formData.append("timeline_months", timelineMonths.value);
    formData.append("preferred_level", preferredLevel.value);

    generatePlanBtn.disabled = true;
    generatePlanBtn.textContent = "Generating...";
    setStatus(planStatus, "Building your personalized roadmap...", "info", true);

    try {
        const response = await fetch("/generate-plan", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!data.success) {
            setStatus(planStatus, `Error: ${data.error}`, "error");
            generatePlanBtn.disabled = false;
            generatePlanBtn.textContent = "Generate Plan";
            return;
        }

        renderGap(data.gap);
        renderRoadmap(data.roadmap);
        renderSkillResources(data.skill_resources);
        renderRoleResources(data.role_resources);
        renderCompanies(data.companies);
        renderJobs(data.jobs);

        resultsSection.classList.remove("hidden");

        summaryRole.textContent = data.selected_role || "—";
        summaryReadiness.textContent = data.gap?.readiness_score ? `${data.gap.readiness_score}%` : "—";

        setStatus(planStatus, "Plan generated successfully.", "success");
        generatePlanBtn.disabled = false;
        generatePlanBtn.textContent = "Generate Plan";

    } catch (error) {
        setStatus(planStatus, `Request failed: ${error}`, "error");
        generatePlanBtn.disabled = false;
        generatePlanBtn.textContent = "Generate Plan";
    }
});

function setStatus(element, message, type = "info", loading = false) {
    element.className = `status-box ${type}`;
    if (loading) {
        element.innerHTML = `<span class="inline-flex"><span class="loader"></span>${escapeHtml(message)}</span>`;
    } else {
        element.textContent = message;
    }
}

function renderSummaryAfterUpload(data) {
    summarySkills.textContent = String(data.skills?.all_skills?.length || 0);
    summaryRole.textContent = data.role_matches?.[0]?.role || "—";
    summaryReadiness.textContent = data.role_matches?.[0]?.readiness_score ? `${data.role_matches[0].readiness_score}%` : "—";
    summaryWords.textContent = String(data.resume_summary?.word_count || 0);
}

function fillRoleDropdown(roleMatches) {
    selectedRoleDropdown.innerHTML = "";

    if (!roleMatches || roleMatches.length === 0) {
        selectedRoleDropdown.innerHTML = `<option value="">No roles found</option>`;
        return;
    }

    roleMatches.forEach((role, index) => {
        const option = document.createElement("option");
        option.value = role.role;
        option.textContent = `${role.role} (${role.readiness_score}%)`;
        if (index === 0) option.selected = true;
        selectedRoleDropdown.appendChild(option);
    });
}

function renderSkills(skillsData) {
    const allSkills = skillsData?.all_skills || [];
    const categorized = skillsData?.categorized_skills || {};

    if (!allSkills.length) {
        skillsBox.innerHTML = `<div class="empty-state">No extracted skills found.</div>`;
        return;
    }

    let html = `
        <div class="info-card">
            <strong>All Skills</strong>
            <div class="chips">
                ${allSkills.map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("")}
            </div>
        </div>
    `;

    html += `<div class="info-card"><strong>Categorized Skills</strong>`;

    Object.keys(categorized).forEach(category => {
        html += `
            <div class="small-label" style="margin-top:12px;"><strong>${escapeHtml(category)}</strong></div>
            <div class="chips">
                ${categorized[category].map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("")}
            </div>
        `;
    });

    html += `</div>`;

    skillsBox.innerHTML = html;
}

function renderRoles(roleMatches) {
    if (!roleMatches || roleMatches.length === 0) {
        rolesBox.innerHTML = `<div class="empty-state">No role matches found.</div>`;
        return;
    }

    let html = "";

    roleMatches.forEach((role, index) => {
        html += `
            <div class="role-card">
                <strong>${index + 1}. ${escapeHtml(role.role)}</strong>
                <div class="small-label">Domain: ${escapeHtml(role.domain || "Unknown")}</div>
                <div class="small-label">Readiness: ${role.readiness_score}%</div>
                <div class="small-label" style="margin-top:10px;">Matched Skills</div>
                <div class="chips">
                    ${(role.matched_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
                </div>
                <div class="small-label" style="margin-top:10px;">Missing Core Skills</div>
                <div class="chips">
                    ${(role.missing_core_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
                </div>
            </div>
        `;
    });

    rolesBox.innerHTML = html;
}

function renderGap(gap) {
    if (!gap || !gap.role) {
        gapBox.innerHTML = `<div class="empty-state">No gap analysis available.</div>`;
        return;
    }

    gapBox.innerHTML = `
        <div class="role-card">
            <strong>${escapeHtml(gap.role)}</strong>
            <div class="small-label">Readiness Score: ${gap.readiness_score}%</div>

            <div class="small-label" style="margin-top:10px;">Present Core</div>
            <div class="chips">
                ${(gap.present_core_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
            </div>

            <div class="small-label" style="margin-top:10px;">Missing Core</div>
            <div class="chips">
                ${(gap.missing_core_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
            </div>

            <div class="small-label" style="margin-top:10px;">Missing Secondary</div>
            <div class="chips">
                ${(gap.missing_secondary_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
            </div>

            <div class="small-label" style="margin-top:10px;">Missing Optional</div>
            <div class="chips">
                ${(gap.missing_optional_skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
            </div>
        </div>
    `;
}

function renderRoadmap(roadmap) {
    if (!roadmap || !roadmap.roadmap || roadmap.roadmap.length === 0) {
        roadmapBox.innerHTML = `<div class="empty-state">No roadmap available.</div>`;
        return;
    }

    let html = "";

    roadmap.roadmap.forEach(phase => {
        html += `
            <div class="role-card">
                <strong>${escapeHtml(phase.phase)}</strong>
                <div class="small-label">Focus: ${escapeHtml(phase.focus)}</div>
                <div class="chips" style="margin-top:10px;">
                    ${(phase.skills || []).map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("") || `<span class="empty-state">None</span>`}
                </div>
            </div>
        `;
    });

    if (roadmap.tips && roadmap.tips.length) {
        html += `
            <div class="info-card">
                <strong>Tips</strong>
                <ul>
                    ${roadmap.tips.map(tip => `<li>${escapeHtml(tip)}</li>`).join("")}
                </ul>
            </div>
        `;
    }

    roadmapBox.innerHTML = html;
}

function renderSkillResources(skillResources) {
    if (!skillResources || Object.keys(skillResources).length === 0) {
        skillResourcesBox.innerHTML = `<div class="empty-state">No skill-based resources available.</div>`;
        return;
    }

    let html = "";

    Object.entries(skillResources).forEach(([skill, resources]) => {
        html += `<div class="resource-card"><strong>${escapeHtml(skill)}</strong>`;

        if (!resources || resources.length === 0) {
            html += `<div class="small-label">No resources found.</div>`;
        } else {
            resources.forEach(res => {
                html += `
                    <div class="small-label" style="margin-top:10px;"><strong>${escapeHtml(res.title || "Unknown")}</strong></div>
                    <div class="small-label">Type: ${escapeHtml(res.type || "Unknown")}</div>
                    <div class="small-label">Level: ${escapeHtml(res.level || "Unknown")}</div>
                    <div class="small-label"><a href="${res.url || "#"}" target="_blank" rel="noopener noreferrer">Open Resource</a></div>
                    <hr>
                `;
            });
        }

        html += `</div>`;
    });

    skillResourcesBox.innerHTML = html;
}

function renderRoleResources(roleResources) {
    if (!roleResources || Object.keys(roleResources).length === 0) {
        roleResourcesBox.innerHTML = `<div class="empty-state">No role-based resources available.</div>`;
        return;
    }

    let html = "";

    Object.entries(roleResources).forEach(([section, skillsMap]) => {
        html += `<div class="info-card"><strong>${formatSectionTitle(section)}</strong>`;

        if (!skillsMap || Object.keys(skillsMap).length === 0) {
            html += `<div class="small-label">No resources in this section.</div>`;
        } else {
            Object.entries(skillsMap).forEach(([skill, resources]) => {
                html += `<div class="small-label" style="margin-top:12px;"><strong>${escapeHtml(skill)}</strong></div>`;

                if (!resources || resources.length === 0) {
                    html += `<div class="small-label">No resources found.</div>`;
                } else {
                    resources.forEach(res => {
                        html += `
                            <div class="small-label">${escapeHtml(res.title || "Unknown")} (${escapeHtml(res.type || "Unknown")}, ${escapeHtml(res.level || "Unknown")})</div>
                            <div class="small-label"><a href="${res.url || "#"}" target="_blank" rel="noopener noreferrer">Open Resource</a></div>
                        `;
                    });
                }
            });
        }

        html += `</div>`;
    });

    roleResourcesBox.innerHTML = html;
}

function renderCompanies(companies) {
    if (!companies || companies.length === 0) {
        companiesBox.innerHTML = `<div class="empty-state">No companies available.</div>`;
        return;
    }

    companiesBox.innerHTML = `
        <div class="list-grid">
            ${companies.map(company => `<span class="chip">${escapeHtml(company)}</span>`).join("")}
        </div>
    `;
}

function renderJobs(jobs) {
    if (!jobs || jobs.length === 0) {
        jobsBox.innerHTML = `<div class="empty-state">No live jobs found right now.</div>`;
        return;
    }

    let html = "";

    jobs.forEach(job => {
        html += `
            <div class="job-card">
                <strong>${escapeHtml(job.title || "Untitled Role")}</strong>
                <div class="small-label">Company: ${escapeHtml(job.company || "Unknown")}</div>
                <div class="small-label">Location: ${escapeHtml(job.location || "Unknown")}</div>
                ${job.description ? `<div class="small-label" style="margin-top:10px;">${escapeHtml(job.description)}</div>` : ""}
                <div class="small-label" style="margin-top:10px;">
                    <a href="${job.url || "#"}" target="_blank" rel="noopener noreferrer">Apply Here</a>
                </div>
            </div>
        `;
    });

    jobsBox.innerHTML = html;
}

function renderResumeDetails(data) {
    rawTextBox.textContent = data.raw_text || "No raw text available.";
    sectionsBox.textContent = JSON.stringify(data.resume_summary?.sections || {}, null, 2);
}

function formatSectionTitle(section) {
    return section
        .replaceAll("_", " ")
        .replace(/\b\w/g, char => char.toUpperCase());
}

function escapeHtml(str) {
    if (str === null || str === undefined) return "";
    return String(str)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}