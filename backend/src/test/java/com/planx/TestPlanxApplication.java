package com.planx;

import org.springframework.boot.SpringApplication;

public class TestPlanxApplication {

	public static void main(String[] args) {
		SpringApplication.from(PlanxApplication::main).with(TestcontainersConfiguration.class).run(args);
	}

}
