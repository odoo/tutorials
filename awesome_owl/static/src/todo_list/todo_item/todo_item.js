import {
    Component,
    xml,
} from "@odoo/owl";

export class TodoItem extends Component {
    static template = xml`
    <li class="py-1">
        <span class="text-body"
                t-att-class="{'text-muted': this.props.isdone, 'text-decoration-line-through': this.props.isdone}"
                t-esc="this.props.description"
                />
    </li>
    `;

    static props = {
        id: Number,
        description: String,
        isdone: Boolean
    }
}
