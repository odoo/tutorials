import {Component, useState, onWillStart} from "@odoo/owl";
import {useService} from "@web/core/utils/hooks";
import {registry} from "@web/core/registry";

export class Properties extends Component {
    static template = "estate.Properties";

    setup() {
        this.propertiesService = useService("properties_service");

        this.state = useState({
            properties: this.propertiesService.properties,
        });

        onWillStart(async () => {
            await this.propertiesService.loadProperties();
        });
    }
}

registry.category("public_components").add(
    "estate.Properties",
    Properties
);