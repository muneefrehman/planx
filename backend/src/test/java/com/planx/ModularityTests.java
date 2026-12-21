package com.planx;

import org.junit.jupiter.api.Test;
import org.springframework.modulith.core.ApplicationModules;

public class ModularityTests {

    private final ApplicationModules modules = ApplicationModules.of(PlanxApplication.class);

    @Test
    void verifiesModularStructure() {
        modules.verify();
    }

}
