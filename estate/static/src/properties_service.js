import {reactive} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {rpc} from "@web/core/network/rpc";

const propertiesService = {
    start() {
        const properties = reactive([]);

        async function loadProperties() {
            const result = await rpc("/properties/data", {});

            properties.splice(0, properties.length, ...result);

            return properties;
        }

        return {
            properties,
            loadProperties,
        };
    },
};

registry.category("services").add(
    "properties_service",
    propertiesService
);