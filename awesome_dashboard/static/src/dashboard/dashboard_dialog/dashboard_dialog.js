import { Component, useState, xml } from "@odoo/owl";
import { CheckBox } from "@web/core/checkbox/checkbox";
import { Dialog } from "@web/core/dialog/dialog";
import { registry } from "@web/core/registry";
import { user } from "@web/core/user";

export class DashboardDialog extends Component {
    static template = xml`
        <Dialog title="'Dashboard Items Configuration'">
            <span>Which cards do you want to see?</span>
            <t t-foreach="items" t-as="item" t-key="item.id">
                <CheckBox value="itemsMap[item.id]" onChange="(checked) => this.onToggle(item.id, checked)">
                    <t t-esc="item.description" />
                </CheckBox>
            </t>
            <t t-set-slot="footer">
                <button class="btn btn-primary" t-on-click="dialogClose">Done</button>
            </t>
        </Dialog>
    `;
    static components = { Dialog, CheckBox };
    static props = { close: Function, onApply: Function, itemsMap: Object };


    setup() {
        this.items = registry.category("awesome_dashboard").get('dashboard_items');
        this.itemsMap = useState({ ...this.props.itemsMap });
    }
    onToggle(itemId, checked) {
        this.itemsMap[itemId] = checked;
    }
    async dialogClose() {
        this.props.onApply(this.itemsMap);

        const removedIds = Object.keys(this.itemsMap).filter((id) => !this.itemsMap[id]);
        await user.setUserSettings("removed_ids", removedIds);

        this.props.close();
    }
}
