import { Component, t, useProps } from "@odoo/owl";
import { CheckBox } from "@web/core/checkbox/checkbox";
import { Dialog } from "@web/core/dialog/dialog";

export class ConfigurationDialog extends Component {
    static template = "awesome_dashboard.ConfigurationDialog";
    static components = { Dialog, CheckBox };

    props = useProps({
        close: t.function(),
        items: t.array(t.object()),
        removedIds: t.signal(t.array(t.string())),
    });

    isChecked(item) {
        return !this.props.removedIds().includes(item.id);
    }

    onChange(checked, item) {
        const removedIds = this.props.removedIds().filter((id) => id !== item.id);
        if (!checked) {
            removedIds.push(item.id);
        }
        this.props.removedIds.set(removedIds);
    }
}
