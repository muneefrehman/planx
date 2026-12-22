package com.planx.user.mapper;

import com.planx.user.UserAccount;
import com.planx.user.UserCredentials;
import com.planx.user.UserMembership;
import com.planx.user.domain.Membership;
import com.planx.user.domain.User;
import org.mapstruct.Mapper;

@Mapper
public interface UserAccountMapper {

    UserAccount toAccount(User user);

    UserCredentials toCredentials(User user);

    UserMembership toMembership(Membership membership);

}
