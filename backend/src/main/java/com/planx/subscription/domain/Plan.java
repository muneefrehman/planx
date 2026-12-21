package com.planx.subscription.domain;

import com.planx.shared.persistence.BaseEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Table;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "plans")
@Getter
@Setter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Plan extends BaseEntity {

    @Column(nullable = false, unique = true)
    private String code;

    @Column(nullable = false)
    private String name;

    private String description;

    // In cents: 4900 = 49,00 €. NULL = individual price
    private Integer monthlyPriceCents;

    // NULL = unlimited
    private Integer maxUsers;

    @Column(nullable = false)
    private boolean active = true;

}
