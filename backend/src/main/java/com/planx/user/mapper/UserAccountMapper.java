package com.planx.user.mapper;

import com.planx.user.Invitation;
import com.planx.user.UserAccount;
import com.planx.user.UserCredentials;
import com.planx.user.UserMembership;
import com.planx.user.domain.Membership;
import com.planx.user.domain.User;
import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

@Mapper
public interface UserAccountMapper {

    UserAccount toAccount(User user);

    UserCredentials toCredentials(User user);

    UserMembership toMembership(Membership membership);

    @Mapping(target = "userId", source = "user.id")
    @Mapping(target = "email", source = "user.email")
    @Mapping(target = "expiresAt", source = "invitationExpiresAt")
    @Mapping(
        target = "accountExists",
        expression = "java(membership.getUser().getStatus() == com.planx.user.UserStatus.ACTIVE)"
    )
    Invitation toInvitation(Membership membership);

}
