const dialog = document.getElementById("studentDialog");
const form = document.getElementById("studentForm");
const title = document.getElementById("dialogTitle");

document.getElementById("openAdd").addEventListener("click", () => {
  form.reset();
  form.action = "/students";
  title.textContent = "Add Student";
  dialog.showModal();
});

document.getElementById("closeDialog").addEventListener("click", () => dialog.close());

document.querySelectorAll(".edit").forEach(button => {
  button.addEventListener("click", () => {
    form.action = `/students/${button.dataset.id}/edit`;
    title.textContent = "Edit Student";
    form.elements.name.value = button.dataset.name;
    form.elements.course.value = button.dataset.course;
    form.elements.email.value = button.dataset.email;
    form.elements.year.value = button.dataset.year;
    dialog.showModal();
  });
});
