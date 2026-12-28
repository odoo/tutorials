import {Component, useState} from "@odoo/owl";
import {Dialog} from "@web/core/dialog/dialog";
import {CheckBox} from "@web/core/checkbox/checkbox";
import {_t} from "@web/core/l10n/translation";

export class ConfigurationDialog extends Component {
    static template = "awesome_dashboard.ConfigurationDialog";
    static components = {Dialog, CheckBox}
    static props = {
        close: Function,
        items: Array,
        disabledItems: Array,
        onApplyConfiguration: Function
    }

    setup() {
        this.title = _t("Dashboard Configuration")
        this.items = useState(
            this.props.items.map((item) => ({
                ...item,
                enabled: !this.props.disabledItems.includes(item.id)
            }))
        );
    }

    onChange(checked, changedItem) {
        changedItem.enabled = checked
    }

    done() {
        const disabledItems = this.items
            .filter((item) => !item.enabled)
            .map((item) => item.id)
        this.props.onApplyConfiguration(disabledItems)
        this.props.close()
    }

}
