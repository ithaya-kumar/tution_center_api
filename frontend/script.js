// Configurable FastAPI backend URL
const API_BASE_URL = "http://187.127.131.244:9002";

const studentForm = document.getElementById("student-form");
const studentIdInput = document.getElementById("student-id");
const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const phoneInput = document.getElementById("phone");
const ageInput = document.getElementById("age");
const gradeInput = document.getElementById("grade");
const teacherIdInput = document.getElementById("teacher_id");

const formTitle = document.getElementById("form-title");
const submitBtn = document.getElementById("submit-btn");
const cancelBtn = document.getElementById("cancel-btn");
const searchInput = document.getElementById("search-input");
const studentsTbody = document.getElementById("students-tbody");
const totalStudentsEl = document.getElementById("total-students");
const loadingEl = document.getElementById("loading");
const statusMessageEl = document.getElementById("status-message");

const emailForm = document.getElementById("email-form");
const emailToInput = document.getElementById("email-to");
const emailSubjectInput = document.getElementById("email-subject");
const emailMessageInput = document.getElementById("email-message");
const sendEmailBtn = document.getElementById("send-email-btn");

let allStudents = [];

function showMessage(text, type = "success") {
  statusMessageEl.textContent = text;
  statusMessageEl.className = `status-message ${type}`;
  setTimeout(() => {
    statusMessageEl.classList.add("hidden");
  }, 4000);
}

function setLoading(isLoading) {
  loadingEl.classList.toggle("hidden", !isLoading);
}

function renderStudents(students) {
  totalStudentsEl.textContent = allStudents.length;

  if (students.length === 0) {
    studentsTbody.innerHTML = `
      <tr>
        <td colspan="8" class="empty-state">No students found.</td>
      </tr>
    `;
    return;
  }

  studentsTbody.innerHTML = students
    .map(
      (s) => `
      <tr>
        <td>${s.id}</td>
        <td>${escapeHtml(s.name)}</td>
        <td>${escapeHtml(s.email)}</td>
        <td>${s.phone ? escapeHtml(s.phone) : "-"}</td>
        <td>${s.age ?? "-"}</td>
        <td>${escapeHtml(s.grade)}</td>
        <td>${s.teacher_id ?? "-"}</td>
        <td class="actions-cell">
          <button class="btn btn-email" onclick="selectEmail('${escapeHtml(s.email)}')">Email</button>
          <button class="btn btn-edit" onclick="editStudent(${s.id})">Edit</button>
          <button class="btn btn-delete" onclick="deleteStudent(${s.id})">Delete</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

async function fetchStudents() {
  setLoading(true);
  try {
    const response = await fetch(`${API_BASE_URL}/students`);
    if (!response.ok) {
      throw new Error("Failed to load students.");
    }
    allStudents = await response.json();
    applySearchFilter();
  } catch (err) {
    showMessage(err.message || "Could not connect to the API.", "error");
  } finally {
    setLoading(false);
  }
}

function applySearchFilter() {
  const query = searchInput.value.trim().toLowerCase();
  if (!query) {
    renderStudents(allStudents);
    return;
  }
  const filtered = allStudents.filter(
    (s) =>
      s.name.toLowerCase().includes(query) ||
      s.email.toLowerCase().includes(query)
  );
  renderStudents(filtered);
}

function resetForm() {
  studentForm.reset();
  studentIdInput.value = "";
  formTitle.textContent = "Add New Student";
  submitBtn.textContent = "Add Student";
  cancelBtn.classList.add("hidden");
}

window.editStudent = function (id) {
  const student = allStudents.find((s) => s.id === id);
  if (!student) return;

  studentIdInput.value = student.id;
  nameInput.value = student.name;
  emailInput.value = student.email;
  phoneInput.value = student.phone || "";
  ageInput.value = student.age ?? "";
  gradeInput.value = student.grade;
  teacherIdInput.value = student.teacher_id ?? "";

  formTitle.textContent = `Edit Student #${student.id}`;
  submitBtn.textContent = "Update Student";
  cancelBtn.classList.remove("hidden");
};

window.deleteStudent = async function (id) {
  if (!confirm(`Are you sure you want to delete student #${id}?`)) return;

  try {
    const response = await fetch(`${API_BASE_URL}/students/${id}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.detail || "Failed to delete student.");
    }
    showMessage(`Student #${id} deleted.`);
    await fetchStudents();
  } catch (err) {
    showMessage(err.message, "error");
  }
};

studentForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const payload = {
    name: nameInput.value.trim(),
    email: emailInput.value.trim(),
    phone: phoneInput.value.trim() || null,
    age: ageInput.value ? Number(ageInput.value) : null,
    grade: gradeInput.value.trim(),
    teacher_id: teacherIdInput.value ? Number(teacherIdInput.value) : null,
  };

  const editingId = studentIdInput.value;
  const url = editingId
    ? `${API_BASE_URL}/students/${editingId}`
    : `${API_BASE_URL}/students`;
  const method = editingId ? "PUT" : "POST";

  try {
    const response = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.detail || "Request failed.");
    }

    showMessage(editingId ? "Student updated successfully!" : "Student added successfully!");
    resetForm();
    await fetchStudents();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

cancelBtn.addEventListener("click", resetForm);
searchInput.addEventListener("input", applySearchFilter);

window.selectEmail = function (email) {
  emailToInput.value = email;
  emailSubjectInput.focus();
};

emailForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  sendEmailBtn.disabled = true;
  sendEmailBtn.textContent = "Sending...";

  try {
    const response = await fetch(`${API_BASE_URL}/send-email`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        to: emailToInput.value.trim(),
        subject: emailSubjectInput.value.trim(),
        message: emailMessageInput.value.trim(),
      }),
    });

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || "Failed to send email.");
    }

    showMessage(data.message || "Email sent successfully!");
    emailForm.reset();
  } catch (err) {
    showMessage(err.message, "error");
  } finally {
    sendEmailBtn.disabled = false;
    sendEmailBtn.textContent = "Send Email";
  }
});

// Initial load
fetchStudents();
