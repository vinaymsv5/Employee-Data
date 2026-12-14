// ==========================================
// 1. BACKEND API CONFIGURATION
// ==========================================

const API_URL = "/api/employees";

let employees = [];


// ==========================================
// 2. HTML ELEMENT REFERENCES
// ==========================================

const employeeForm = document.getElementById("employeeForm");

const employeeTable = document.getElementById("employeeTable");

const employeeId = document.getElementById("employeeId");

const nameInput = document.getElementById("name");

const emailInput = document.getElementById("email");

const departmentInput = document.getElementById("department");

const roleInput = document.getElementById("role");

const searchInput = document.getElementById("searchInput");

const totalEmployees = document.getElementById("totalEmployees");

const totalDepartments = document.getElementById("totalDepartments");

const formTitle = document.getElementById("formTitle");

const submitButton = document.getElementById("submitButton");

const cancelButton = document.getElementById("cancelButton");

const emptyMessage = document.getElementById("emptyMessage");


// ==========================================
// 3. COMMON API REQUEST FUNCTION
// ==========================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {

        ...options,

        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }

    });

    const data = await response.json();

    if (!response.ok) {

        throw new Error(
            data.error || "API request failed"
        );

    }

    return data;

}


// ==========================================
// 4. GET EMPLOYEES FROM BACKEND
// ==========================================

async function loadEmployees() {

    try {

        const data = await apiRequest(API_URL);

        employees = data.employees;

        displayEmployees();

    } catch (error) {

        console.error("Unable to load employees:", error);

        alert("Backend connection failed: " + error.message);

    }

}


// ==========================================
// 5. DISPLAY EMPLOYEES
// ==========================================

function displayEmployees(employeeList = employees) {

    employeeTable.replaceChildren();

    emptyMessage.hidden = employeeList.length !== 0;


    employeeList.forEach(function(employee) {

        const row = document.createElement("tr");


        const idCell = document.createElement("td");

        idCell.textContent = employee.id;


        const nameCell = document.createElement("td");

        nameCell.textContent = employee.name;


        const emailCell = document.createElement("td");

        emailCell.textContent = employee.email;


        const departmentCell = document.createElement("td");

        departmentCell.textContent = employee.department;


        const roleCell = document.createElement("td");

        roleCell.textContent = employee.role;


        const actionCell = document.createElement("td");


        const editButton = document.createElement("button");

        editButton.textContent = "Edit";

        editButton.className = "edit-button";

        editButton.addEventListener("click", function() {

            editEmployee(employee.id);

        });


        const deleteButton = document.createElement("button");

        deleteButton.textContent = "Delete";

        deleteButton.className = "delete-button";

        deleteButton.addEventListener("click", function() {

            deleteEmployee(employee.id);

        });


        actionCell.append(editButton, deleteButton);


        row.append(
            idCell,
            nameCell,
            emailCell,
            departmentCell,
            roleCell,
            actionCell
        );


        employeeTable.appendChild(row);

    });


    updateStatistics();

}


// ==========================================
// 6. UPDATE STATISTICS
// ==========================================

function updateStatistics() {

    totalEmployees.textContent = employees.length;

    const departments = new Set(

        employees.map(function(employee) {

            return employee.department;

        })

    );

    totalDepartments.textContent = departments.size;

}


// ==========================================
// 7. ADD OR UPDATE EMPLOYEE
// ==========================================

employeeForm.addEventListener("submit", async function(event) {

    event.preventDefault();


    const id = employeeId.value;

    const employeeData = {

        name: nameInput.value.trim(),

        email: emailInput.value.trim(),

        department: departmentInput.value,

        role: roleInput.value.trim()

    };


    submitButton.disabled = true;

    try {

        if (id) {

            // UPDATE existing employee

            await apiRequest(

                `${API_URL}/${encodeURIComponent(id)}`,

                {

                    method: "PUT",

                    body: JSON.stringify(employeeData)

                }

            );

            alert("Employee updated successfully!");

        } else {

            // CREATE new employee

            await apiRequest(API_URL, {

                method: "POST",

                body: JSON.stringify(employeeData)

            });

            alert("Employee added successfully!");

        }


        await loadEmployees();

        resetForm();

    } catch (error) {

        console.error("Employee operation failed:", error);

        alert(error.message);

    } finally {

        submitButton.disabled = false;

    }

});


// ==========================================
// 8. EDIT EMPLOYEE
// ==========================================

function editEmployee(id) {

    const employee = employees.find(function(employee) {

        return employee.id === id;

    });


    if (!employee) {

        alert("Employee not found");

        return;

    }


    employeeId.value = employee.id;

    nameInput.value = employee.name;

    emailInput.value = employee.email;

    departmentInput.value = employee.department;

    roleInput.value = employee.role;


    formTitle.textContent = "Update Employee";

    submitButton.textContent = "Update Employee";

    cancelButton.hidden = false;


    employeeForm.scrollIntoView({

        behavior: "smooth",

        block: "center"

    });

}


// ==========================================
// 9. DELETE EMPLOYEE
// ==========================================

async function deleteEmployee(id) {

    const confirmation = confirm(

        "Are you sure you want to delete this employee?"

    );


    if (!confirmation) {

        return;

    }


    try {

        await apiRequest(

            `${API_URL}/${encodeURIComponent(id)}`,

            {

                method: "DELETE"

            }

        );


        alert("Employee deleted successfully!");

        await loadEmployees();

    } catch (error) {

        console.error("Delete failed:", error);

        alert(error.message);

    }

}


// ==========================================
// 10. SEARCH EMPLOYEES
// ==========================================

searchInput.addEventListener("input", function() {

    const searchValue = searchInput.value.toLowerCase().trim();


    const filteredEmployees = employees.filter(function(employee) {

        return (

            employee.name.toLowerCase().includes(searchValue) ||

            employee.email.toLowerCase().includes(searchValue) ||

            employee.department.toLowerCase().includes(searchValue) ||

            employee.role.toLowerCase().includes(searchValue)

        );

    });


    displayEmployees(filteredEmployees);

});


// ==========================================
// 11. RESET FORM
// ==========================================

function resetForm() {

    employeeForm.reset();

    employeeId.value = "";

    formTitle.textContent = "Add New Employee";

    submitButton.textContent = "Add Employee";

    cancelButton.hidden = true;

}


cancelButton.addEventListener("click", function() {

    resetForm();

});


// ==========================================
// 12. INITIALIZE APPLICATION
// ==========================================

loadEmployees();