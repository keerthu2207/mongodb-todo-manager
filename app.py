
import streamlit as st
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId


# PAGE CONFIGURATION


st.set_page_config(
    page_title="My Todo App",
    page_icon="",
    layout="wide"
)


# MONGODB CONNECTION


client = MongoClient("mongodb://localhost:27017/")
db = client["TodoDB"]
tasks = db["Tasks"]

# PAGE HEADER

st.title("My To-Do List")
st.write("Manage your daily tasks with MongoDB.")

st.divider()


# TASK STATISTICS


all_tasks = list(tasks.find())

total = len(all_tasks)
completed = sum(1 for task in all_tasks if task.get("status") == "Completed")
pending = total - completed

col1, col2, col3 = st.columns(3)

col1.metric("Total Tasks", total)
col2.metric("Pending Tasks", pending)
col3.metric("Completed Tasks", completed)

st.divider()


# ADD NEW TASK


st.subheader("Add New Task")

with st.form("add_task_form"):

    title = st.text_input("Task Title")
    description = st.text_area("Description")

    col1, col2 = st.columns(2)

    with col1:
        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )

    with col2:
        status = st.selectbox(
            "Status",
            ["Pending", "In Progress", "Completed"]
        )

    submitted = st.form_submit_button("Add Task")

    if submitted:

        if title.strip():

            new_task = {
                "title": title.strip(),
                "description": description,
                "priority": priority,
                "status": status,
                "created_at": datetime.now()
            }

            tasks.insert_one(new_task)

            st.success("Task added successfully!")
            st.rerun()

        else:
            st.warning("Please enter a task title.")

st.divider()


# DISPLAY TASKS


st.subheader("📋 Your Tasks")

filter_status = st.selectbox(
    "Filter by Status",
    ["All", "Pending", "In Progress", "Completed"]
)

if filter_status == "All":
    displayed_tasks = list(
        tasks.find().sort("created_at", -1)
    )
else:
    displayed_tasks = list(
        tasks.find({"status": filter_status})
        .sort("created_at", -1)
    )

if not displayed_tasks:
    st.info("No tasks found.")

for task in displayed_tasks:

    with st.container(border=True):

        col1, col2 = st.columns([4, 1])

        with col1:
            st.markdown(f"### {task['title']}")
            st.write(task.get("description", ""))

            st.caption(
                f"Priority: {task.get('priority', 'Medium')} | "
                f"Status: {task.get('status', 'Pending')}"
            )

        with col2:

            task_id = task["_id"]

            if st.button("Edit", key=f"edit_{task_id}"):

                st.session_state["editing_task"] = str(task_id)
                st.rerun()

            if st.button("Delete", key=f"delete_{task_id}"):

                tasks.delete_one({"_id": task_id})
                st.success("Task deleted!")
                st.rerun()


# UPDATE TASK


if "editing_task" in st.session_state:

    st.divider()
    st.subheader("Update Task")

    selected_task = tasks.find_one({
        "_id": ObjectId(st.session_state["editing_task"])
    })

    if selected_task:

        with st.form("update_task_form"):

            updated_title = st.text_input(
                "Task Title",
                value=selected_task["title"]
            )

            updated_description = st.text_area(
                "Description",
                value=selected_task.get("description", "")
            )

            updated_status = st.selectbox(
                "Status",
                ["Pending", "In Progress", "Completed"],
                index=["Pending", "In Progress", "Completed"].index(
                    selected_task.get("status", "Pending")
                )
            )

            save = st.form_submit_button("Save Changes")

            if save:

                if updated_title.strip():

                    tasks.update_one(
                        {"_id": selected_task["_id"]},
                        {
                            "$set": {
                                "title": updated_title.strip(),
                                "description": updated_description,
                                "status": updated_status
                            }
                        }
                    )

                    del st.session_state["editing_task"]

                    st.success("Task updated!")
                    st.rerun()

                else:
                    st.warning("Task title cannot be empty.")

    if st.button("Cancel Editing"):
        del st.session_state["editing_task"]
        st.rerun()
