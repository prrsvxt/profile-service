from src.domain.entities.user_profile import UserProfile as DomainUserProfile
from src.infrastructure.models.user_profile import UserProfile as UserProfileModel


class UserProfileMapper:
    def to_model(self, profile: DomainUserProfile) -> UserProfileModel:
        return UserProfileModel(
            id=profile.id,
            user_id=profile.user_id,
            display_name=profile.display_name,
            bio=profile.bio,
        )

    def to_domain(self, model: UserProfileModel) -> DomainUserProfile:
        return DomainUserProfile(
            id=model.id,
            user_id=model.user_id,
            display_name=model.display_name,
            bio=model.bio,
        )
