import { Component, useState, useRef, onMounted } from "@odoo/owl";
import { TodoItem } from "./todo_item/todo_item";

export class TodoList extends Component {
    static template = "awesome_owl.todolist";

    setup() {
        this.todos = useState([]);
        this.nextId = 1;

        this.todoInputRef = useRef('todoInput');
        onMounted(() => {
            this.todoInputRef.el.focus();
        });
    }

    addTodo(event) {
        if (event.keyCode == 13 && event.target.value.trim()) {
            this.todos.push({
                id: this.nextId++,
                description: event.target.value,
                isdone: false,
            })
            event.target.value = "";
        }
    }
    toggleTodoitemState(todoitemId) {
        const todoitem = this.todos.find((todoitem) => todoitem.id == todoitemId)
        todoitem.isdone = !todoitem.isdone;
    }
    deleteTodoitem(todoitemId){
        const todoitemIndex = this.todos.findIndex((todoitem) => todoitem.id == todoitemId)
        if (todoitemIndex >= 0){
            this.todos.splice(todoitemIndex,1)
        }
    }   

    static components = { TodoItem };
}
