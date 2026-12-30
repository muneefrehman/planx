package com.planx.subscription;

/** @param maxUsers null means unlimited */
public record PlanInfo(String code, String name, Integer maxUsers) {}
