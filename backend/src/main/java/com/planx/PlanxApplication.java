package com.planx;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

@SpringBootApplication
@ConfigurationPropertiesScan
public class PlanxApplication {

	public static void main(String[] args) {
		SpringApplication.run(PlanxApplication.class, args);
	}

}
